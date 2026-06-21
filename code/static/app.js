(function() {
  const originalLog = console.log.bind(console);
  console.log = (...args) => {
    const now = new Date();
    const hh = String(now.getHours()).padStart(2, '0');
    const mm = String(now.getMinutes()).padStart(2, '0');
    const ss = String(now.getSeconds()).padStart(2, '0');
    const ms  = String(now.getMilliseconds()).padStart(3, '0');
    originalLog(`[${hh}:${mm}:${ss}.${ms}]`, ...args);
  };
})();

const statusDiv     = document.getElementById("status");
const messagesDiv   = document.getElementById("messages");
const speedSlider   = document.getElementById("speedSlider");
speedSlider.disabled = true;

let socket = null;
let audioContext = null;
let mediaStream = null;
let micWorkletNode = null;
let ttsWorkletNode = null;

let isTTSPlaying = false;
let ignoreIncomingTTS = false;
let isRecording = false;

let chatHistory = [];
let typingUser = "";
let typingAssistant = "";

// --- batching + fixed 8-byte header ---
const BATCH_SAMPLES = 2048;
const HEADER_BYTES  = 8;
const FRAME_BYTES   = BATCH_SAMPLES * 2;
const MESSAGE_BYTES = HEADER_BYTES + FRAME_BYTES;

const bufferPool = [];
let batchBuffer = null;
let batchView = null;
let batchInt16 = null;
let batchOffset = 0;

function initBatch() {
  if (!batchBuffer) {
    batchBuffer = bufferPool.pop() || new ArrayBuffer(MESSAGE_BYTES);
    batchView   = new DataView(batchBuffer);
    batchInt16  = new Int16Array(batchBuffer, HEADER_BYTES);
    batchOffset = 0;
  }
}

function flushBatch() {
  const ts = Date.now() & 0xFFFFFFFF;
  batchView.setUint32(0, ts, false);
  const flags = isTTSPlaying ? 1 : 0;
  batchView.setUint32(4, flags, false);

  socket.send(batchBuffer);

  bufferPool.push(batchBuffer);
  batchBuffer = null;
}

function flushRemainder() {
  if (batchOffset > 0) {
    for (let i = batchOffset; i < BATCH_SAMPLES; i++) batchInt16[i] = 0;
    flushBatch();
  }
}

function initAudioContext() {
  if (!audioContext) audioContext = new AudioContext();
}

function base64ToInt16Array(b64) {
  const raw = atob(b64);
  const buf = new ArrayBuffer(raw.length);
  const view = new Uint8Array(buf);
  for (let i = 0; i < raw.length; i++) view[i] = raw.charCodeAt(i);
  return new Int16Array(buf);
}

/* ---- HAL 9000 state helpers ---- */
function setHalListening(active) {
  if (active) {
    document.body.classList.add('hal-listening');
    statusDiv.textContent = "LISTENING...";
  } else {
    document.body.classList.remove('hal-listening');
  }
}

function setHalSpeaking(active) {
  if (active) {
    document.body.classList.add('hal-speaking');
    statusDiv.textContent = "SPEAKING...";
  } else {
    document.body.classList.remove('hal-speaking');
  }
}

function clearHalStates() {
  document.body.classList.remove('hal-listening', 'hal-speaking');
  const eye = document.getElementById("halEyeWrapper");
  if (eye) eye.setAttribute("data-tooltip", "CLICK TO TALK");
}
/* -------------------------------- */

async function startRawPcmCapture() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        sampleRate: { ideal: 24000 }, channelCount: 1,
        echoCancellation: true, noiseSuppression: true
      }
    });
    mediaStream = stream;
    initAudioContext();
    await audioContext.audioWorklet.addModule('/static/pcmWorkletProcessor.js');
    micWorkletNode = new AudioWorkletNode(audioContext, 'pcm-worklet-processor');

    micWorkletNode.port.onmessage = ({ data }) => {
      const incoming = new Int16Array(data);
      let read = 0;
      while (read < incoming.length) {
        initBatch();
        const toCopy = Math.min(incoming.length - read, BATCH_SAMPLES - batchOffset);
        batchInt16.set(incoming.subarray(read, read + toCopy), batchOffset);
        batchOffset += toCopy; read += toCopy;
        if (batchOffset === BATCH_SAMPLES) flushBatch();
      }
    };

    const source = audioContext.createMediaStreamSource(stream);
    source.connect(micWorkletNode);
    setHalListening(true);
    isRecording = true;
    halEyeWrapper.setAttribute("data-tooltip", "CLICK TO STOP MIC");
  } catch (err) {
    statusDiv.textContent = "MIC ACCESS DENIED";
    console.error(err);
  }
}

/* Stop mic but keep socket + TTS alive (listen to response) */
function stopRecordingOnly() {
  if (micWorkletNode) { micWorkletNode.disconnect(); micWorkletNode = null; }
  if (mediaStream) { mediaStream.getAudioTracks().forEach(t => t.stop()); mediaStream = null; }
  flushRemainder();
  document.body.classList.remove('hal-listening');
  isRecording = false;
  statusDiv.textContent = "WAITING...";
  halEyeWrapper.setAttribute("data-tooltip", "CLICK TO TALK AGAIN");
}

/* Re-start mic on an existing open socket */
async function startRecordingAgain() {
  if (isRecording) return;
  await startRawPcmCapture();
}

async function setupTTSPlayback() {
  await audioContext.audioWorklet.addModule('/static/ttsPlaybackProcessor.js');
  ttsWorkletNode = new AudioWorkletNode(audioContext, 'tts-playback-processor');

  ttsWorkletNode.port.onmessage = (event) => {
    const { type } = event.data;
    if (type === 'ttsPlaybackStarted') {
      if (!isTTSPlaying && socket && socket.readyState === WebSocket.OPEN) {
        isTTSPlaying = true;
        setHalSpeaking(true);
        console.log("TTS playback started.");
        socket.send(JSON.stringify({ type: 'tts_start' }));
      }
    } else if (type === 'ttsPlaybackStopped') {
      if (isTTSPlaying && socket && socket.readyState === WebSocket.OPEN) {
        isTTSPlaying = false;
        setHalSpeaking(false);
        console.log("TTS playback stopped.");
        socket.send(JSON.stringify({ type: 'tts_stop' }));
      }
    }
  };
  ttsWorkletNode.connect(audioContext.destination);
}

function cleanupAudio() {
  if (micWorkletNode) { micWorkletNode.disconnect(); micWorkletNode = null; }
  if (ttsWorkletNode) { ttsWorkletNode.disconnect(); ttsWorkletNode = null; }
  if (audioContext) { audioContext.close(); audioContext = null; }
  if (mediaStream) { mediaStream.getAudioTracks().forEach(t => t.stop()); mediaStream = null; }
  isRecording = false;
  clearHalStates();
}

function renderMessages() {
  messagesDiv.innerHTML = "";
  chatHistory.forEach(msg => {
    const bubble = document.createElement("div");
    bubble.className = `bubble ${msg.role}`;
    bubble.textContent = msg.content;
    messagesDiv.appendChild(bubble);
  });
  if (typingUser) {
    const typing = document.createElement("div");
    typing.className = "bubble user typing";
    typing.innerHTML = escapeHtml(typingUser) + '<span class="cursor-blink"></span>';
    messagesDiv.appendChild(typing);
  }
  if (typingAssistant) {
    const typing = document.createElement("div");
    typing.className = "bubble assistant typing";
    typing.innerHTML = escapeHtml(typingAssistant) + '<span class="cursor-blink"></span>';
    messagesDiv.appendChild(typing);
  }
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function handleJSONMessage({ type, content }) {
  if (type === "partial_user_request") {
    typingUser = content?.trim() ? escapeHtml(content) : "";
    renderMessages(); return;
  }
  if (type === "final_user_request") {
    if (content?.trim()) chatHistory.push({ role: "user", content, type: "final" });
    typingUser = "";
    renderMessages(); return;
  }
  if (type === "partial_assistant_answer") {
    typingAssistant = content?.trim() ? escapeHtml(content) : "";
    renderMessages(); return;
  }
  if (type === "final_assistant_answer") {
    if (content?.trim()) chatHistory.push({ role: "assistant", content, type: "final" });
    typingAssistant = "";
    setHalSpeaking(false);
    renderMessages(); return;
  }
  if (type === "tts_chunk") {
    if (ignoreIncomingTTS) return;
    const int16Data = base64ToInt16Array(content);
    if (ttsWorkletNode) ttsWorkletNode.port.postMessage(int16Data);
    return;
  }
  if (type === "tts_interruption") {
    if (ttsWorkletNode) ttsWorkletNode.port.postMessage({ type: "clear" });
    isTTSPlaying = false; ignoreIncomingTTS = false; setHalSpeaking(false);
    return;
  }
  if (type === "stop_tts") {
    if (ttsWorkletNode) ttsWorkletNode.port.postMessage({ type: "clear" });
    isTTSPlaying = false; ignoreIncomingTTS = true; setHalSpeaking(false);
    console.log("TTS playback stopped.");
    socket.send(JSON.stringify({ type: 'tts_stop' }));
    return;
  }
}

function escapeHtml(str) {
  return (str ?? '').replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// UI Controls

document.getElementById("clearBtn").onclick = () => {
  chatHistory = []; typingUser = typingAssistant = "";
  renderMessages();
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ type: 'clear_history' }));
  }
};

speedSlider.addEventListener("input", (e) => {
  const speedValue = parseInt(e.target.value);
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({ type: 'set_speed', speed: speedValue }));
  }
  console.log("Speed setting changed to:", speedValue);
});

document.getElementById("startBtn").onclick = async () => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    if (isRecording) { statusDiv.textContent = "ALREADY RECORDING"; return; }
    /* already connected but mic off — just restart mic */
    await startRecordingAgain();
    return;
  }
  statusDiv.textContent = "INITIALIZING...";

  const wsProto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  socket = new WebSocket(`${wsProto}//${location.host}/ws`);

  socket.onopen = async () => {
    statusDiv.textContent = "CONNECTED";
    await startRawPcmCapture();
    await setupTTSPlayback();
    speedSlider.disabled = false;
  };

  socket.onmessage = (evt) => {
    if (typeof evt.data === "string") {
      try { handleJSONMessage(JSON.parse(evt.data)); }
      catch (e) { console.error("Error parsing message:", e); }
    }
  };

  socket.onclose = () => {
    statusDiv.textContent = "CONNECTION CLOSED";
    flushRemainder(); cleanupAudio(); speedSlider.disabled = true;
    isRecording = false;
  };

  socket.onerror = (err) => {
    statusDiv.textContent = "CONNECTION ERROR";
    cleanupAudio(); console.error(err); speedSlider.disabled = true;
    isRecording = false;
  };
};

document.getElementById("stopBtn").onclick = () => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    flushRemainder(); socket.close();
  }
  cleanupAudio(); statusDiv.textContent = "STOPPED";
};

document.getElementById("copyBtn").onclick = () => {
  const text = chatHistory
    .map(msg => `${msg.role.charAt(0).toUpperCase() + msg.role.slice(1)}: ${msg.content}`)
    .join('\n');
  navigator.clipboard.writeText(text)
    .then(() => console.log("Conversation copied to clipboard"))
    .catch(err => console.error("Copy failed:", err));
};

/* ---- Click on HAL eye toggles recording ---- */
const halEyeWrapper = document.getElementById("halEyeWrapper");
halEyeWrapper.onclick = async () => {
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    /* State: IDLE → connect + start recording */
    document.getElementById("startBtn").click();
  } else if (isRecording) {
    /* State: RECORDING → stop mic, keep socket for response */
    stopRecordingOnly();
  } else {
    /* State: CONNECTED (mic off) → resume recording on same session */
    await startRecordingAgain();
  }
};

/* ---- Toggle conversation panel inside widget ---- */
const appContainer = document.getElementById("app");
const chatToggleBtn = document.getElementById("chatToggle");
chatToggleBtn.onclick = () => {
  appContainer.classList.toggle("chat-visible");
  const isVisible = appContainer.classList.contains("chat-visible");
  chatToggleBtn.title = isVisible ? "Hide conversation" : "Show conversation";
  chatToggleBtn.classList.toggle("active", isVisible);
  if (isVisible) renderMessages();
};

// First render
renderMessages();
