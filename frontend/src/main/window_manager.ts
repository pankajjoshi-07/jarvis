import { app, BrowserWindow, screen, type BrowserWindowConstructorOptions } from 'electron';
import path from 'node:path';
import fs from 'node:fs';

export type WindowType =
  | 'main'
  | 'assistant'
  | 'voice'
  | 'settings'
  | 'developer'
  | 'workflow'
  | 'logs'
  | 'notification'
  | 'capture';

interface WindowStateData {
  width: number;
  height: number;
  x?: number;
  y?: number;
  isMaximized?: boolean;
}

/**
 * Enterprise Window Management System for Aegis AI.
 * Handles the registry, factory, persistence, recovery, and security defaults
 * for all current and future system windows.
 */
export class WindowManager {
  private readonly registry = new Map<WindowType, BrowserWindow>();
  private readonly stateFilePath: string;
  private isDev: boolean;

  constructor() {
    this.stateFilePath = path.join(app.getPath('userData'), 'window-states.json');
    this.isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;
  }

  // ==========================================
  // 1. Persistence & Window States
  // ==========================================

  private loadWindowState(type: WindowType, defaultWidth: number, defaultHeight: number): WindowStateData {
    try {
      if (fs.existsSync(this.stateFilePath)) {
        const fileContent = fs.readFileSync(this.stateFilePath, 'utf-8');
        const allStates = JSON.parse(fileContent);
        if (allStates[type]) {
          return allStates[type];
        }
      }
    } catch (err) {
      console.error(`Failed to load window state for ${type}`, err);
    }
    return { width: defaultWidth, height: defaultHeight };
  }

  private saveWindowState(type: WindowType, state: WindowStateData): void {
    try {
      let allStates: Record<string, WindowStateData> = {};
      if (fs.existsSync(this.stateFilePath)) {
        allStates = JSON.parse(fs.readFileSync(this.stateFilePath, 'utf-8'));
      }
      allStates[type] = state;
      fs.writeFileSync(this.stateFilePath, JSON.stringify(allStates, null, 2), 'utf-8');
    } catch (err) {
      console.error(`Failed to save window state for ${type}`, err);
    }
  }

  // ==========================================
  // 2. Factory Pattern for Secure BrowserWindows
  // ==========================================

  public createWindow(type: WindowType): BrowserWindow {
    // Return existing instance if active to save memory resources
    if (this.registry.has(type)) {
      const existingWin = this.registry.get(type)!;
      if (!existingWin.isDestroyed()) {
        existingWin.show();
        existingWin.focus();
        return existingWin;
      }
    }

    // Set configuration defaults per Window Type
    let defaultWidth = 1024;
    let defaultHeight = 768;
    let customOptions: BrowserWindowConstructorOptions = {};

    switch (type) {
      case 'main':
        defaultWidth = 1280;
        defaultHeight = 800;
        customOptions = { frame: false, titleBarStyle: 'hidden' };
        break;
      case 'assistant':
        defaultWidth = 350;
        defaultHeight = 600;
        customOptions = { frame: false, transparent: true, alwaysOnTop: true };
        break;
      case 'voice':
        defaultWidth = 400;
        defaultHeight = 250;
        customOptions = { frame: false, transparent: true, alwaysOnTop: true, resizable: false };
        break;
      case 'settings':
        defaultWidth = 800;
        defaultHeight = 600;
        break;
      case 'developer':
        defaultWidth = 900;
        defaultHeight = 700;
        break;
      case 'workflow':
        defaultWidth = 1100;
        defaultHeight = 750;
        break;
      case 'logs':
        defaultWidth = 700;
        defaultHeight = 500;
        break;
      case 'notification':
        defaultWidth = 300;
        defaultHeight = 150;
        customOptions = { frame: false, transparent: true, alwaysOnTop: true, resizable: false };
        break;
      case 'capture':
        // Screen capture overlays span across full monitor structures
        const primaryDisplay = screen.getPrimaryDisplay();
        defaultWidth = primaryDisplay.bounds.width;
        defaultHeight = primaryDisplay.bounds.height;
        customOptions = {
          frame: false,
          transparent: true,
          alwaysOnTop: true,
          fullscreen: true,
          movable: false,
          resizable: false
        };
        break;
    }

    // Load persisted bounds or use default variables
    const persistedState = this.loadWindowState(type, defaultWidth, defaultHeight);

    // Strict Security and Performance webPreferences
    const baseOptions: BrowserWindowConstructorOptions = {
      width: persistedState.width,
      height: persistedState.height,
      x: persistedState.x,
      y: persistedState.y,
      show: false, // Prevents layout flashing
      webPreferences: {
        preload: path.join(__dirname, '../preload/index.js'),
        contextIsolation: true,
        sandbox: true,
        nodeIntegration: false,
        backgroundThrottling: type !== 'main'
      },
      ...customOptions
    };

    const win = new BrowserWindow(baseOptions);
    this.registry.set(type, win);

    // Recovery & Window state listeners
    win.on('close', () => {
      if (!win.isDestroyed()) {
        const bounds = win.getBounds();
        this.saveWindowState(type, {
          width: bounds.width,
          height: bounds.height,
          x: bounds.x,
          y: bounds.y,
          isMaximized: win.isMaximized()
        });
      }
    });

    win.on('closed', () => {
      this.registry.delete(type);
    });

    win.on('unresponsive', () => {
      console.warn(`Window ${type} became unresponsive. Triggering reload recovery...`);
      win.reload();
    });

    win.webContents.on('render-process-gone', (_event, details) => {
      console.error(`Render process gone for ${type}. Reason: ${details.reason}. Recovering...`);
      if (details.reason !== 'clean-exit') {
        win.reload();
      }
    });

    // Window Snapping / Positioning optimizations
    if (persistedState.isMaximized) {
      win.maximize();
    }

    // Load correct URL routes pointing to React SPA
    const rendererUrl = this.isDev
      ? 'http://localhost:5173/'
      : `file://${path.join(__dirname, '../renderer/index.html')}`;

    // Target react routing via hash variables fallback
    const targetRoute = type === 'main' ? '' : `#/${type}`;
    win.loadURL(`${rendererUrl}${targetRoute}`).catch((err) => {
      console.error(`Failed to load URL for window ${type}`, err);
    });

    // Lazy load show window
    win.once('ready-to-show', () => {
      win.show();
    });

    return win;
  }

  // ==========================================
  // 3. API Control Interface Methods
  // ==========================================

  public createMainWindow(): BrowserWindow {
    return this.createWindow('main');
  }

  public getMainWindow(): BrowserWindow | null {
    return this.registry.get('main') || null;
  }

  public showMainWindow(): void {
    const main = this.getMainWindow();
    if (main) {
      if (main.isMinimized()) main.restore();
      main.show();
      main.focus();
    } else {
      this.createMainWindow();
    }
  }

  public toggleMainWindow(): void {
    const main = this.getMainWindow();
    if (main) {
      if (main.isVisible()) {
        main.hide();
      } else {
        this.showMainWindow();
      }
    }
  }

  public closeAll(): void {
    for (const win of this.registry.values()) {
      if (!win.isDestroyed()) {
        win.close();
      }
    }
    this.registry.clear();
  }
}
