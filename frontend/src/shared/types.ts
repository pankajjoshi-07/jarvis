/**
 * Aegis AI Global Shared Types & Contracts.
 * Central type definitions acting as the contract between the Electron Main process,
 * Preload script, React UI Renderer, FastAPI Backend, WebSockets, and Multi-Agent services.
 */

// ==========================================
// 1. Core Application & States
// ==========================================

/** System theme options. */
export type Theme = 'light' | 'dark' | 'custom';

/** High-level application state enum. */
export type AppState = 'idle' | 'listening' | 'speaking' | 'processing' | 'executing' | 'error';

/** Window state mapping tracking screen bounds. */
export interface WindowState {
  readonly width: number;
  readonly height: number;
  readonly x: number;
  readonly y: number;
  readonly isMinimized: boolean;
  readonly isMaximized: boolean;
  readonly isFocused: boolean;
}

/** User preference schema. */
export interface UserPreferences {
  readonly theme: Theme;
  readonly locale: string;
  readonly enableVoiceActivation: boolean;
  readonly enableScreenAnalytics: boolean;
  readonly fallbackAIProvider: 'openai' | 'ollama';
  readonly autoStartOnBoot: boolean;
}

/** Application base details. */
export interface Application {
  readonly id: string;
  readonly version: string;
  readonly name: string;
  readonly state: AppState;
  readonly preferences: UserPreferences;
  readonly windowState: WindowState;
}

// ==========================================
// 2. Telemetry, System, & Health
// ==========================================

/** Detailed CPU and RAM usage parameters. */
export interface PerformanceMetrics {
  readonly cpuPercent: number;
  readonly memoryPercent: number;
  readonly memoryUsageBytes: number;
  readonly diskIoReadKbps: number;
  readonly diskIoWriteKbps: number;
}

/** Process properties telemetry tracker. */
export interface ProcessInfo {
  readonly pid: number;
  readonly name: string;
  readonly cpuUsage: number;
  readonly memoryUsageBytes: number;
}

/** Aggregated system telemetry payload. */
export interface Telemetry {
  readonly timestamp: string;
  readonly systemPerformance: PerformanceMetrics;
  readonly processes: readonly ProcessInfo[];
  readonly backendUptimeSec: number;
}

/** Backend API container health indicators. */
export interface HealthStatus {
  readonly status: 'ok' | 'degraded' | 'critical';
  readonly version: string;
  readonly databaseConnected: boolean;
  readonly activeServices: readonly string[];
}

// ==========================================
// 3. Security, Roles & Settings
// ==========================================

/** App settings configuration keys overrides. */
export interface Settings {
  readonly apiHost: string;
  readonly apiPort: number;
  readonly openaiApiKey?: string;
  readonly openaiModel: string;
  readonly ollamaUrl: string;
  readonly ollamaModel: string;
  readonly whisperModelSize: string;
  readonly ttsVoice: string;
  readonly easyocrGpuEnabled: boolean;
}

/** Security rights definitions. */
export type UserRole = 'admin' | 'developer' | 'guest';

// ==========================================
// 4. Events & Notifications
// ==========================================

/** Client UI notification card data structure. */
export interface Notification {
  readonly id: string;
  readonly type: 'info' | 'success' | 'warning' | 'error';
  readonly title: string;
  readonly message: string;
  readonly timestamp: string;
  readonly durationMs?: number;
}

// ==========================================
// 5. Shared API Responses
// ==========================================

export interface SuccessResponse<T> {
  readonly success: true;
  readonly data: T;
}

export interface ErrorResponse {
  readonly success: false;
  readonly error: {
    readonly code: string;
    readonly message: string;
    readonly details?: string;
  };
}

// ==========================================
// 6. IPC Interface Message Payloads
// ==========================================

/** Discriminated union of IPC messages sent from UI. */
export type IPCMessage =
  | { readonly type: 'window:toggle' }
  | { readonly type: 'settings:get' }
  | { readonly type: 'settings:set'; readonly payload: Settings }
  | { readonly type: 'system:kill-process'; readonly pid: number };

/** Discriminated union of IPC responses returned to UI. */
export type IPCResponse =
  | { readonly success: true; readonly payload?: unknown }
  | { readonly success: false; readonly error: string };

// ==========================================
// 7. Automation Interfaces
// ==========================================

/** Supported system automation action types. */
export type AutomationType = 'click' | 'type' | 'hotkey' | 'focus_window' | 'run_process';

export interface AutomationRequest {
  readonly id: string;
  readonly type: AutomationType;
  readonly targetSelector?: string;
  readonly coordinates?: readonly [number, number];
  readonly textInput?: string;
  readonly hotkeys?: readonly string[];
  readonly processPath?: string;
}

export interface AutomationResponse {
  readonly id: string;
  readonly success: boolean;
  readonly executionTimeMs: number;
  readonly message?: string;
}

// ==========================================
// 8. Vision & OCR Schemas
// ==========================================

export interface VisionRequest {
  readonly captureType: 'full_screen' | 'monitor' | 'region';
  readonly monitorIndex?: number;
  readonly regionBounds?: readonly [number, number, number, number]; // [x, y, w, h]
}

export interface VisionBoundingBox {
  readonly x_min: number;
  readonly y_min: number;
  readonly x_max: number;
  readonly y_max: number;
}

export interface VisionItem {
  readonly text: string;
  readonly confidence: number;
  readonly boundingBox: VisionBoundingBox;
}

export interface VisionResponse {
  readonly screenshotPath: string;
  readonly width: number;
  readonly height: number;
  readonly items: readonly VisionItem[];
}

// ==========================================
// 9. Voice & Audio Elements
// ==========================================

export interface VoiceRequest {
  readonly action: 'start_listening' | 'stop_listening' | 'speak';
  readonly textToSpeak?: string;
  readonly voiceOverride?: string;
}

export interface VoiceResponse {
  readonly transcribedText?: string;
  readonly audioPath?: string;
  readonly durationSec?: number;
  readonly isInterrupted: boolean;
}

// ==========================================
// 10. AI Planning & Agents
// ==========================================

/** Single reasoning action step. */
export interface ReasoningStep {
  readonly id: number;
  readonly agentName: string;
  readonly reasoning: string;
  readonly actionName: string;
  readonly actionArguments: Record<string, unknown>;
  readonly actionStatus: 'pending' | 'success' | 'failed';
  readonly actionResult?: string;
}

export interface AIResponse {
  readonly prompt: string;
  readonly completion: string;
  readonly steps: readonly ReasoningStep[];
  readonly totalTokensUsed: number;
}

/** Direct atomic task mapping. */
export interface Task {
  readonly id: string;
  readonly description: string;
  readonly status: 'pending' | 'running' | 'success' | 'failed';
  readonly result?: string;
}

/** Orchestrated multi-step workflows. */
export interface Workflow {
  readonly id: string;
  readonly name: string;
  readonly tasks: readonly Task[];
  readonly status: 'idle' | 'running' | 'completed' | 'failed';
}

export interface Agent {
  readonly id: string;
  readonly name: string;
  readonly role: string;
  readonly activeTask?: string;
  readonly status: 'idle' | 'thinking' | 'acting';
}

export interface Intent {
  readonly classification: 'chat' | 'automation' | 'developer' | 'general';
  readonly confidence: number;
  readonly parameters: Record<string, unknown>;
}

export interface Command {
  readonly id: string;
  readonly action: string;
  readonly args: Record<string, unknown>;
}

export interface CommandResult {
  readonly commandId: string;
  readonly success: boolean;
  readonly payload?: unknown;
}

export interface Action {
  readonly id: string;
  readonly handler: string;
  readonly params: Record<string, unknown>;
}

export interface ActionResult {
  readonly actionId: string;
  readonly success: boolean;
  readonly result?: string;
}

export interface Skill {
  readonly id: string;
  readonly name: string;
  readonly description: string;
  readonly requiredPermissions: readonly string[];
}

export interface ExecutionState {
  readonly currentStepIndex: number;
  readonly activeAgentId?: string;
  readonly runtimeErrors: readonly string[];
}

// ==========================================
// 11. Memory Systems
// ==========================================

export interface MemoryEntry {
  readonly id: string;
  readonly vectorId: string;
  readonly content: string;
  readonly category: string;
  readonly timestamp: string;
  readonly associationIds: readonly string[];
}

export interface ChatMessage {
  readonly role: 'user' | 'assistant' | 'system';
  readonly content: string;
  readonly timestamp: string;
  readonly reasoningSteps?: readonly ReasoningStep[];
}

export interface Conversation {
  readonly id: string;
  readonly title: string;
  readonly messages: readonly ChatMessage[];
}

// ==========================================
// 12. Plugin SDK
// ==========================================

export interface PluginManifest {
  readonly id: string;
  readonly name: string;
  readonly version: string;
  readonly entryPoint: string;
  readonly requiredPermissions: readonly string[];
  readonly author: string;
}

export interface Plugin {
  readonly id: string;
  readonly enabled: boolean;
  readonly manifest: PluginManifest;
  readonly config: Record<string, unknown>;
}

// ==========================================
// 13. Distributed WebSockets Events
// ==========================================

/** WebSocket custom event channel channels payloads. */
export type EventPayload =
  | { readonly type: 'telemetry'; readonly data: Telemetry }
  | { readonly type: 'notification'; readonly data: Notification }
  | { readonly type: 'voice_stream'; readonly audioChunk: string }
  | { readonly type: 'workflow_update'; readonly data: Workflow };

export interface WebSocketEvent {
  readonly channel: string;
  readonly payload: EventPayload;
}
