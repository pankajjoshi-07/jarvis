/**
 * Aegis AI Strictly-Typed IPC Channels.
 * Defines constant strings used to trigger Electron Main APIs.
 */
export const IPC_CHANNELS = {
  /* Window Management */
  TOGGLE_WINDOW: 'window:toggle',
  MINIMIZE_WINDOW: 'window:minimize',
  MAXIMIZE_WINDOW: 'window:maximize',
  CLOSE_WINDOW: 'window:close',

  /* Theme and Configuration */
  GET_THEME: 'theme:get',
  SET_THEME: 'theme:set',
  GET_CONFIG: 'config:get',
  SET_CONFIG: 'config:set',

  /* OS and Process Telemetry */
  GET_SYSTEM_STATS: 'system:stats',
  LAUNCH_APP: 'system:launch-app',
  KILL_PROCESS: 'system:kill-process',

  /* Automation & System Events */
  TRIGGER_AUTOMATION: 'automation:run',
  SCREENSHOT_CAPTURE: 'vision:screenshot',
  SPEECH_PLAYBACK: 'speech:play',
} as const

export type IpcChannelKeys = typeof IPC_CHANNELS[keyof typeof IPC_CHANNELS]
