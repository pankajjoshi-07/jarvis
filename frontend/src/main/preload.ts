import { contextBridge, ipcRenderer } from 'electron'
import { IPC_CHANNELS } from '../shared/ipc_channels'
import type { Settings, Theme, PerformanceMetrics } from '../shared/types'

// Strict isolated API definitions exposed to React Renderer
const electronAPI = {
  /* Window Management Actions */
  toggleWindow: (): Promise<void> => ipcRenderer.invoke(IPC_CHANNELS.TOGGLE_WINDOW),
  minimizeWindow: (): Promise<void> => ipcRenderer.invoke(IPC_CHANNELS.MINIMIZE_WINDOW),
  maximizeWindow: (): Promise<void> => ipcRenderer.invoke(IPC_CHANNELS.MAXIMIZE_WINDOW),
  closeWindow: (): Promise<void> => ipcRenderer.invoke(IPC_CHANNELS.CLOSE_WINDOW),

  /* Theme and Configuration Management */
  getTheme: (): Promise<Theme> => ipcRenderer.invoke(IPC_CHANNELS.GET_THEME),
  setTheme: (theme: Theme): Promise<void> => ipcRenderer.invoke(IPC_CHANNELS.SET_THEME, theme),
  getConfig: (): Promise<Settings> => ipcRenderer.invoke(IPC_CHANNELS.GET_CONFIG),
  setConfig: (config: Settings): Promise<void> => ipcRenderer.invoke(IPC_CHANNELS.SET_CONFIG, config),

  /* Telemetry and System Control */
  getSystemStats: (): Promise<PerformanceMetrics> => ipcRenderer.invoke(IPC_CHANNELS.GET_SYSTEM_STATS),
  launchApp: (filepath: string): Promise<number> => ipcRenderer.invoke(IPC_CHANNELS.LAUNCH_APP, filepath),
  killProcess: (pid: number): Promise<boolean> => ipcRenderer.invoke(IPC_CHANNELS.KILL_PROCESS, pid),

  /* Automation Actions */
  triggerScreenshot: (): Promise<string> => ipcRenderer.invoke(IPC_CHANNELS.SCREENSHOT_CAPTURE),

  /* WebSocket Events Listeners */
  onWebSocketEvent: (callback: (channel: string, payload: unknown) => void): void => {
    // Clear existing listeners to prevent duplicates
    ipcRenderer.removeAllListeners('ws-event')
    ipcRenderer.on('ws-event', (_event, channel: string, payload: unknown) => callback(channel, payload))
  }
}

contextBridge.exposeInMainWorld('electronAPI', electronAPI)

// Export type wrapper for window globals declaration
export type ElectronAPI = typeof electronAPI
export { }
