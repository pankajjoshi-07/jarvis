/**
 * Aegis AI Enterprise System Enums.
 * Centralized enum architecture shared across Electron Main, React Renderer, FastAPI, and Plugin SDK.
 * All enums use PascalCase and define explicit string/number values to avoid magic strings.
 */

/** High-level application lifecycle states. */
export enum ApplicationState {
  Initializing = 'INITIALIZING',
  Ready = 'READY',
  Terminating = 'TERMINATING',
  Error = 'ERROR'
}

/** Electron window presentation states. */
export enum WindowState {
  Normal = 'NORMAL',
  Minimized = 'MINIMIZED',
  Maximized = 'MAXIMIZED',
  Closed = 'CLOSED'
}

/** Theme mode choices. */
export enum ThemeMode {
  Light = 'LIGHT',
  Dark = 'DARK',
  Custom = 'CUSTOM'
}

/** UI Color Scheme presets. */
export enum ColorScheme {
  Default = 'DEFAULT',
  HighContrast = 'HIGH_CONTRAST',
  Warm = 'WARM',
  Neon = 'NEON'
}

/** Logging level definitions. */
export enum LogLevel {
  Debug = 'DEBUG',
  Info = 'INFO',
  Warning = 'WARNING',
  Error = 'ERROR',
  Critical = 'CRITICAL'
}

/** Notification UI categories. */
export enum NotificationType {
  Info = 'INFO',
  Success = 'SUCCESS',
  Warning = 'WARNING',
  Error = 'ERROR'
}

/** Notification priority levels for screen presentation. */
export enum NotificationPriority {
  Low = 0,
  Medium = 1,
  High = 2,
  Critical = 3
}

/** IPC Channel mapping keys. */
export enum IPCChannel {
  ToggleWindow = 'window:toggle',
  MinimizeWindow = 'window:minimize',
  MaximizeWindow = 'window:maximize',
  CloseWindow = 'window:close',
  GetTheme = 'theme:get',
  SetTheme = 'theme:set',
  GetConfig = 'config:get',
  SetConfig = 'config:set',
  GetSystemStats = 'system:stats',
  LaunchApp = 'system:launch-app',
  KillProcess = 'system:kill-process',
  TriggerAutomation = 'automation:run',
  ScreenshotCapture = 'vision:screenshot',
  SpeechPlayback = 'speech:play'
}

/** OS Automation click and text actions. */
export enum AutomationAction {
  Click = 'CLICK',
  DoubleClick = 'DOUBLE_CLICK',
  RightClick = 'RIGHT_CLICK',
  Type = 'TYPE',
  Hotkey = 'HOTKEY',
  FocusWindow = 'FOCUS_WINDOW',
  LaunchProcess = 'LAUNCH_PROCESS'
}

/** Status parameters for automation step run. */
export enum AutomationStatus {
  Pending = 'PENDING',
  Running = 'RUNNING',
  Success = 'SUCCESS',
  Failed = 'FAILED',
  Aborted = 'ABORTED'
}

/** Supported Language Model API providers. */
export enum AIProvider {
  OpenAI = 'OPENAI',
  Ollama = 'OLLAMA',
  Anthropic = 'ANTHROPIC',
  Google = 'GOOGLE',
  Custom = 'CUSTOM'
}

/** Planning model reasoning profiles. */
export enum ReasoningMode {
  Fast = 'FAST',
  Standard = 'STANDARD',
  DeepPlanning = 'DEEP_PLANNING',
  CoT = 'CHAIN_OF_THOUGHT'
}

/** Voice recording status parameters. */
export enum VoiceState {
  Silent = 'SILENT',
  Listening = 'LISTENING',
  Transcribing = 'TRANSCRIBING',
  Speaking = 'SPEAKING',
  Interrupted = 'INTERRUPTED'
}

/** Wake Word detector loops states. */
export enum WakeWordState {
  Disabled = 'DISABLED',
  Listening = 'LISTENING',
  Triggered = 'TRIGGERED'
}

/** Local speech transcription engine providers. */
export enum SpeechEngine {
  FasterWhisper = 'FASTER_WHISPER',
  SystemDefault = 'SYSTEM_DEFAULT'
}

/** Voice text to speech synthesis service providers. */
export enum TTSProvider {
  EdgeTTS = 'EDGE_TTS',
  SystemDefault = 'SYSTEM_DEFAULT'
}

/** Vision analyzer active state modes. */
export enum VisionState {
  Idle = 'IDLE',
  Capturing = 'CAPTURING',
  Analyzing = 'ANALYZING',
  ScanningOCR = 'SCANNING_OCR'
}

/** OCR text detector engines. */
export enum OCRProvider {
  EasyOCR = 'EASY_OCR',
  Tesseract = 'TESSERACT'
}

/** Semantic memory context category tags. */
export enum MemoryType {
  Episodic = 'EPISODIC',
  Semantic = 'SEMANTIC',
  Factual = 'FACTUAL',
  Conversation = 'CONVERSATION'
}

/** Memory entry storage priorities. */
export enum MemoryPriority {
  ShortTerm = 'SHORT_TERM',
  MediumTerm = 'MEDIUM_TERM',
  LongTerm = 'LONG_TERM'
}

/** Reasoning Agent specialization categories. */
export enum AgentType {
  Planner = 'PLANNER',
  Coder = 'CODER',
  Browser = 'BROWSER',
  DesktopAutomation = 'DESKTOP_AUTOMATION',
  VisionAnalyzer = 'VISION_ANALYZER'
}

/** Active agent operational states. */
export enum AgentState {
  Idle = 'IDLE',
  Thinking = 'THINKING',
  Acting = 'ACTING',
  Blocked = 'BLOCKED'
}

/** Orchestrated workflow state trackers. */
export enum WorkflowStatus {
  Idle = 'IDLE',
  Running = 'RUNNING',
  Completed = 'COMPLETED',
  Failed = 'FAILED',
  Cancelled = 'CANCELLED'
}

/** Atomic task completion status markers. */
export enum TaskStatus {
  Pending = 'PENDING',
  Running = 'RUNNING',
  Completed = 'COMPLETED',
  Failed = 'FAILED'
}

/** Thread/Process Execution queue parameters. */
export enum ExecutionStatus {
  Queued = 'QUEUED',
  Running = 'RUNNING',
  Completed = 'COMPLETED',
  Failed = 'FAILED',
  Timeout = 'TIMEOUT'
}

/** Thread prioritization rules. */
export enum ExecutionPriority {
  Low = 'LOW',
  Normal = 'NORMAL',
  High = 'HIGH'
}

/** Command execution categorization tags. */
export enum CommandType {
  System = 'SYSTEM',
  User = 'USER',
  Module = 'MODULE'
}

/** Command invocation origins. */
export enum CommandSource {
  UI = 'UI',
  Voice = 'VOICE',
  Schedule = 'SCHEDULE',
  Agent = 'AGENT'
}

/** Automated web controller platforms. */
export enum BrowserType {
  HeadlessChromium = 'HEADLESS_CHROMIUM',
  Chrome = 'CHROME',
  Edge = 'EDGE'
}

/** Target OS definitions. */
export enum OperatingSystem {
  Windows = 'WINDOWS',
  MacOS = 'MACOS',
  Linux = 'LINUX'
}

/** Installed plugin activation toggles. */
export enum PluginState {
  Unloaded = 'UNLOADED',
  Loaded = 'LOADED',
  Enabled = 'ENABLED',
  Disabled = 'DISABLED',
  Error = 'ERROR'
}

/** Plugins sandbox permissions privileges definitions. */
export enum PluginPermission {
  FileSystemRead = 'FILE_SYSTEM_READ',
  FileSystemWrite = 'FILE_SYSTEM_WRITE',
  ProcessExecution = 'PROCESS_EXECUTION',
  NetworkAccess = 'NETWORK_ACCESS',
  SystemAutomation = 'SYSTEM_AUTOMATION'
}

/** Security authentication authorization clearance tiers. */
export enum SecurityLevel {
  Guest = 'GUEST',
  User = 'USER',
  Developer = 'DEVELOPER',
  Administrator = 'ADMINISTRATOR'
}

/** Security permissions check classifications. */
export enum PermissionType {
  Allow = 'ALLOW',
  Prompt = 'PROMPT',
  Deny = 'DENY'
}

/** Metric log types. */
export enum TelemetryEvent {
  AppStart = 'APP_START',
  AppClose = 'APP_CLOSE',
  CommandRun = 'COMMAND_RUN',
  PerformanceUsage = 'PERFORMANCE_USAGE',
  ErrorLogged = 'ERROR_LOGGED'
}

/** System load thresholds warnings. */
export enum PerformanceLevel {
  Optimal = 'OPTIMAL',
  Moderate = 'MODERATE',
  Heavy = 'HEAVY',
  Critical = 'CRITICAL'
}

/** Standardized Application error code keys. */
export enum ErrorCode {
  Unauthorized = 'ERR_UNAUTHORIZED',
  PermissionDenied = 'ERR_PERMISSION_DENIED',
  Timeout = 'ERR_TIMEOUT',
  DatabaseError = 'ERR_DATABASE',
  NetworkError = 'ERR_NETWORK',
  InvalidParameters = 'ERR_INVALID_PARAMETERS',
  RuntimeFailure = 'ERR_RUNTIME'
}

/** WebSocket transmission event channels channels. */
export enum WebSocketEventType {
  Telemetry = 'telemetry',
  Notification = 'notification',
  VoiceStream = 'voice_stream',
  WorkflowUpdate = 'workflow_update',
  Pong = 'pong'
}

/** API endpoints readiness variables. */
export enum APIStatus {
  Online = 'ONLINE',
  Offline = 'OFFLINE',
  Maintenance = 'MAINTENANCE'
}

/** Health check details variables. */
export enum HealthStatus {
  Healthy = 'HEALTHY',
  Degraded = 'DEGRADED',
  Unhealthy = 'UNHEALTHY'
}

/** Network socket connection states. */
export enum ConnectionState {
  Disconnected = 'DISCONNECTED',
  Connecting = 'CONNECTING',
  Connected = 'CONNECTED',
  Reconnecting = 'RECONNECTING'
}

/** Distribution branches definitions. */
export enum UpdateChannel {
  Stable = 'STABLE',
  Beta = 'BETA',
  Alpha = 'ALPHA',
  Developer = 'DEVELOPER'
}
