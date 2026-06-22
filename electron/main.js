const { app, BrowserWindow, Tray, Menu, screen, session, ipcMain } = require('electron');
const path = require('path');
const net = require('net');

const SERVER_HOST = 'localhost';
const SERVER_PORT = 8000;
const SERVER_URL = `http://${SERVER_HOST}:${SERVER_PORT}`;

let mainWindow = null;
let tray = null;
let isQuitting = false;

// ── Splash screen HTML (shown while waiting for server) ────────────────
const SPLASH_HTML = `data:text/html;charset=utf-8,${encodeURIComponent(`<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><style>
  html,body{margin:0;padding:0;height:100%;background:transparent}
  body{display:flex;align-items:center;justify-content:center;font-family:'Courier New',monospace;color:#e74c3c}
  .msg{font-size:13px;letter-spacing:4px;text-transform:uppercase;animation:pulse 1.5s ease-in-out infinite}
  @keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
</style></head>
<body><div class="msg">Connecting to HAL 9000...</div></body>
</html>`)}`;

// ── Wait for backend server to be reachable ───────────────────────────
function waitForServer(host, port, timeoutMs = 30000) {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    const tryConnect = () => {
      const socket = new net.Socket();
      socket.setTimeout(2000);
      socket.on('connect', () => { socket.destroy(); resolve(); });
      socket.on('error', () => {
        socket.destroy();
        if (Date.now() - start > timeoutMs) {
          reject(new Error(`Server at ${host}:${port} not reachable after ${timeoutMs}ms`));
        } else {
          setTimeout(tryConnect, 1500);
        }
      });
      socket.on('timeout', () => {
        socket.destroy();
        if (Date.now() - start > timeoutMs) {
          reject(new Error(`Server at ${host}:${port} not reachable after ${timeoutMs}ms`));
        } else {
          setTimeout(tryConnect, 1500);
        }
      });
      socket.connect(port, host);
    };
    tryConnect();
  });
}

// ── Create the main window ────────────────────────────────────────────
function createWindow() {
  const { height: screenH } = screen.getPrimaryDisplay().workAreaSize;

  mainWindow = new BrowserWindow({
    width: 240,
    height: 290,
    x: 8,
    y: screenH - 298,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    resizable: false,
    skipTaskbar: false,
    hasShadow: false,
    backgroundColor: '#00000000',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
    },
  });

  // Auto-grant mic permission
  session.defaultSession.setPermissionRequestHandler(
    (webContents, permission, callback) => {
      callback(permission === 'media');
    }
  );

  // Show splash while server is unreachable
  mainWindow.loadURL(SPLASH_HTML);

  waitForServer(SERVER_HOST, SERVER_PORT)
    .then(() => {
      console.log('Server ready, loading app...');
      mainWindow.loadURL(SERVER_URL);
    })
    .catch((err) => {
      console.error(err.message);
      mainWindow.loadURL(`data:text/html;charset=utf-8,${encodeURIComponent(`<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
  html,body{margin:0;padding:0;height:100%;background:transparent}
  body{display:flex;align-items:center;justify-content:center;font-family:'Courier New',monospace;color:#e74c3c}
  .msg{font-size:13px;letter-spacing:4px;text-transform:uppercase;text-align:center;line-height:1.6}
</style></head>
<body><div class="msg">Connection failed<br><span style="font-size:10px;color:#7f8c8d">Make sure Docker is running</span></div></body>
</html>`)}`);
    });

  // Hide to tray instead of quitting
  mainWindow.on('close', (e) => {
    if (!isQuitting) {
      e.preventDefault();
      mainWindow.hide();
    }
  });

  // DevTools in development
  if (process.env.NODE_ENV === 'development') {
    mainWindow.webContents.openDevTools({ mode: 'detach' });
  }
}

// ── System tray ────────────────────────────────────────────────────────
function createTray() {
  const iconPath = path.join(__dirname, 'assets', 'tray-icon.png');
  tray = new Tray(iconPath);

  const contextMenu = Menu.buildFromTemplate([
    { label: 'Show HAL 9000', click: () => mainWindow.show() },
    { label: 'Hide HAL 9000', click: () => mainWindow.hide() },
    { type: 'separator' },
    { label: 'Quit', click: () => { isQuitting = true; app.quit(); } },
  ]);

  tray.setToolTip('HAL 9000 Voice Chat');
  tray.setContextMenu(contextMenu);
  tray.on('click', () => {
    if (mainWindow.isVisible()) {
      mainWindow.hide();
    } else {
      mainWindow.show();
    }
  });
}

// ── IPC handlers from renderer ─────────────────────────────────────────
ipcMain.on('hal-move', (event, { dx, dy }) => {
  const win = BrowserWindow.fromWebContents(event.sender);
  if (!win) return;
  const [x, y] = win.getPosition();
  win.setPosition(x + dx, y + dy);
});

ipcMain.on('hal-quit', () => {
  isQuitting = true;
  app.quit();
});

ipcMain.on('hal-resize', (event, { w, h }) => {
  const win = BrowserWindow.fromWebContents(event.sender);
  if (!win) return;
  win.setSize(w, h);
});

// ── App lifecycle ──────────────────────────────────────────────────────
app.whenReady().then(() => {
  createTray();
  createWindow();
});

app.on('window-all-closed', () => {
  // Keep alive via tray
});

app.on('before-quit', () => {
  isQuitting = true;
});