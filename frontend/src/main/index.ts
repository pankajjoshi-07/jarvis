import { app, ipcMain, Tray, Menu, session, shell, nativeImage } from 'electron';
import path from 'node:path';
import fs from 'node:fs';
import { WindowManager } from './window_manager';
import { IPC_CHANNELS } from '../shared/constants/ipc_channels';
import type { Theme, Settings } from '../shared/types';

// ==========================================
// 1. Core State & Logger Configurations
// ==========================================

let tray: Tray | null = null;
let windowManager: WindowManager | null = null;
const logFilePath = path.join(app.getPath('userData'), 'aegis_electron.log');

/**
 * Enterprise Logger mapping entries to disk.
 */
function logInfo(message: string): void {
  const logEntry = `[${new Date().toISOString()}] [INFO] ${message}\n`;
  console.log(message);
  fs.appendFileSync(logFilePath, logEntry, 'utf-8');
}

function logError(message: string, error?: unknown): void {
  const errorMsg = error instanceof Error ? error.stack : String(error);
  const logEntry = `[${new Date().toISOString()}] [ERROR] ${message} - ${errorMsg || ''}\n`;
  console.error(message, error);
  fs.appendFileSync(logFilePath, logEntry, 'utf-8');
}

// ==========================================
// 2. Single Instance & Protocol Handlers
// ==========================================

const gotTheLock = app.requestSingleInstanceLock();
if (!gotTheLock) {
  logInfo('Another instance is running. Terminating...');
  app.quit();
} else {
  app.on('second-instance', (_event, commandLine) => {
    logInfo('Second instance launched. Restoring window...');
    if (windowManager) {
      windowManager.showMainWindow();
      // Handle deep links from commandLine args
      handleDeepLink(commandLine);
    }
  });
}

// Set protocol client for deep linking: aegis-ai://
if (process.defaultApp) {
  if (process.argv.length >= 2) {
    app.setAsDefaultProtocolClient('aegis-ai', process.execPath, [path.resolve(process.argv[1])]);
  }
} else {
  app.setAsDefaultProtocolClient('aegis-ai');
}

function handleDeepLink(argv: string[]): void {
  const link = argv.find((arg) => arg.startsWith('aegis-ai://'));
  if (link) {
    logInfo(`Handling deep link callback: ${link}`);
    // Parse protocol params and dispatch events to UI
    if (windowManager?.getMainWindow()) {
      windowManager.getMainWindow()?.webContents.send('deep-link', link);
    }
  }
}

// ==========================================
// 3. Security Configurations & CSP
// ==========================================

function configureSecurity(): void {
  logInfo('Configuring Electron security parameters...');

  // Setup Content Security Policy (CSP) header override
  session.defaultSession.webRequest.onHeadersReceived((details, callback) => {
    callback({
      responseHeaders: {
        ...details.responseHeaders,
        'Content-Security-Policy': [
          "default-src 'self' 'unsafe-inline' ws://127.0.0.1:8000 http://127.0.0.1:8000; " +
          "script-src 'self' 'unsafe-inline'; " +
          "object-src 'none'; " +
          "img-src 'self' data: https://picsum.photos https://images.unsplash.com;"
        ]
      }
    });
  });

  // Strict permission request handlers
  session.defaultSession.setPermissionRequestHandler((_webContents, permission, callback) => {
    const allowedPermissions: string[] = [];
    if (allowedPermissions.includes(permission)) {
      logInfo(`Approved permission call: ${permission}`);
      callback(true);
    } else {
      logInfo(`Blocked permission request: ${permission}`);
      callback(false);
    }
  });

  // Block navigate actions to external sites globally
  app.on('web-contents-created', (_event, contents) => {
    contents.setWindowOpenHandler((details) => {
      logInfo(`Intercepted window open trigger: ${details.url}`);
      shell.openExternal(details.url).catch((err) => logError('Failed to open external url', err));
      return { action: 'deny' };
    });
  });
}

// ==========================================
// 4. IPC Handler Registrations
// ==========================================

function registerIPCHandlers(): void {
  logInfo('Registering main process IPC handlers...');

  /* Window Management IPCs */
  ipcMain.handle(IPC_CHANNELS.TOGGLE_WINDOW, (): void => {
    windowManager?.toggleMainWindow();
  });

  ipcMain.handle(IPC_CHANNELS.MINIMIZE_WINDOW, (): void => {
    windowManager?.getMainWindow()?.minimize();
  });

  ipcMain.handle(IPC_CHANNELS.MAXIMIZE_WINDOW, (): void => {
    const win = windowManager?.getMainWindow();
    if (win) {
      if (win.isMaximized()) {
        win.unmaximize();
      } else {
        win.maximize();
      }
    }
  });

  ipcMain.handle(IPC_CHANNELS.CLOSE_WINDOW, (): void => {
    windowManager?.getMainWindow()?.close();
  });

  /* Configs and System Telemetry IPCs */
  ipcMain.handle(IPC_CHANNELS.GET_THEME, (): Theme => {
    return 'dark'; // Fallback settings theme
  });

  ipcMain.handle(IPC_CHANNELS.SET_THEME, (_event, theme: Theme): void => {
    logInfo(`Setting client theme state: ${theme}`);
  });

  ipcMain.handle(IPC_CHANNELS.GET_CONFIG, (): Settings => {
    // Returns default configurations mappings stub
    return {
      apiHost: '127.0.0.1',
      apiPort: 8000,
      openaiModel: 'gpt-4o',
      ollamaUrl: 'http://127.0.0.1:11434',
      ollamaModel: 'llama3',
      whisperModelSize: 'base',
      ttsVoice: 'en-US-EmmaMultilingualNeural',
      easyocrGpuEnabled: false
    };
  });

  ipcMain.handle(IPC_CHANNELS.SET_CONFIG, (_event, config: Settings): void => {
    logInfo(`Received settings updates: ${JSON.stringify(config)}`);
  });
}

// ==========================================
// 5. System Tray & Application Menu
// ==========================================

function createSystemTray(): void {
  logInfo('Building system tray icon contexts...');
  const iconPath = path.join(app.getAppPath(), 'dist/favicon.ico');
  
  try {
    tray = new Tray(iconPath);
  } catch {
    // Fallback stub frame allocation using nativeImage for headless builds
    tray = new Tray(nativeImage.createEmpty());
  }

  const contextMenu = Menu.buildFromTemplate([
    { label: 'Show Aegis AI', click: () => windowManager?.showMainWindow() },
    { label: 'Minimize to Tray', click: () => windowManager?.getMainWindow()?.hide() },
    { type: 'separator' },
    { label: 'Quit Application', click: () => app.quit() }
  ]);

  tray.setToolTip('Aegis AI Assistant');
  tray.setContextMenu(contextMenu);
}

function configureAppMenu(): void {
  // Empty application menu context to prevent default chromium menus presentation
  Menu.setApplicationMenu(null);
}

// ==========================================
// 6. Application Bootstrap Loop
// ==========================================

async function bootstrap(): Promise<void> {
  logInfo('Aegis AI application bootstrap sequence starting...');
  
  // High-performance CPU optimization toggles
  app.commandLine.appendSwitch('disable-background-timer-throttling');
  app.commandLine.appendSwitch('enable-gpu-rasterization');
  
  await app.whenReady();
  
  configureSecurity();
  registerIPCHandlers();
  configureAppMenu();
  
  windowManager = new WindowManager();
  windowManager.createMainWindow();
  
  createSystemTray();
  
  // Handle protocol deep links launched on boot
  handleDeepLink(process.argv);
}

// Graceful application lifecycle teardown hooks
app.on('window-all-closed', () => {
  logInfo('All application windows closed.');
  if (process.platform !== 'darwin') {
    // In server setups, keep background services running
  }
  app.quit();
});

app.on('before-quit', () => {
  logInfo('Application exiting. Clearing threads and connections pools...');
});

app.on('will-quit', () => {
  logInfo('Aegis AI runtime successfully shut down.');
});

// Boot the application
bootstrap().catch((err) => {
  logError('Fatal boot Exception caught during bootstrap', err);
  app.quit();
});
