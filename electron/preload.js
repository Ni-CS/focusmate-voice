const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('halWindow', {
  move: (dx, dy) => ipcRenderer.send('hal-move', { dx, dy }),
  resize: (w, h) => ipcRenderer.send('hal-resize', { w, h }),
  quit: () => ipcRenderer.send('hal-quit'),
});

// Mark that we're inside Electron so CSS can adapt
window.addEventListener('DOMContentLoaded', () => {
  document.body.classList.add('is-electron');
});

// Send initial size after page loads
window.addEventListener('load', () => {
  setTimeout(() => {
    if (window.halWindow && window.halWindow.resize) {
      window.halWindow.resize(240, 290);
    }
  }, 200);
});