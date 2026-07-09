import type { Theme, WindowState, Settings } from '../types';

/**
 * Type keys for Electron Inter-Process Communication (IPC) events.
 */
export enum IpcEventType {
  WindowResize = 'ipc:window-resize',
  ThemeChanged = 'ipc:theme-changed',
  ConfigUpdated = 'ipc:config-updated',
  ProcessKilled = 'ipc:process-killed'
}

/**
 * Base IPC Event envelope.
 */
export interface IpcEvent<T> {
  readonly type: IpcEventType;
  readonly timestamp: string;
  readonly payload: T;
}

/* IPC Event Payloads */
export interface WindowResizePayload {
  readonly windowState: WindowState;
}

export interface ThemeChangedPayload {
  readonly theme: Theme;
}

export interface ConfigUpdatedPayload {
  readonly settings: Settings;
}

export interface ProcessKilledPayload {
  readonly pid: number;
  readonly success: boolean;
}
