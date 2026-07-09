/**
 * Aegis AI IPC Channels Constants.
 * Centralized constant string definitions for Electron main-renderer communication channels.
 */

export const IPC_CHANNELS = {
  /* Window controls actions */
  TOGGLE_WINDOW: 'window:toggle',
  MINIMIZE_WINDOW: 'window:minimize',
  MAXIMIZE_WINDOW: 'window:maximize',
  CLOSE_WINDOW: 'window:close',

  /* Theme and parameters configurations */
  GET_THEME: 'theme:get',
  SET_THEME: 'theme:set',
  GET_CONFIG: 'config:get',
  SET_CONFIG: 'config:set',

  /* Process and telemetry actions */
  GET_SYSTEM_STATS: 'system:stats',
  LAUNCH_APP: 'system:launch-app',
  KILL_PROCESS: 'system:kill-process',

  /* Automation capabilities */
  TRIGGER_AUTOMATION: 'automation:run',
  SCREENSHOT_CAPTURE: 'vision:screenshot',
  SPEECH_PLAYBACK: 'speech:play',
} as const;

export type IpcChannelKeys = typeof IPC_CHANNELS[keyof typeof IPC_CHANNELS];
