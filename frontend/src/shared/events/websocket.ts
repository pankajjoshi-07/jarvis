import type {
  ChatMessage,
  ReasoningStep,
  Workflow
} from '../types';

// ==========================================
// 1. Base Event Specifications
// ==========================================

/**
 * Global enum for all system event types.
 * Prevents magic strings and acts as the event dispatcher keys.
 */
export enum SystemEventType {
  /* Application Lifecycle */
  AppStarted = 'app:started',
  AppReady = 'app:ready',
  AppClosing = 'app:closing',
  AppShutdown = 'app:shutdown',

  /* Network & Connections */
  Connected = 'conn:connected',
  Disconnected = 'conn:disconnected',
  Reconnect = 'conn:reconnect',
  Heartbeat = 'conn:heartbeat',
  Health = 'conn:health',

  /* Conversations */
  MessageSent = 'chat:message-sent',
  MessageReceived = 'chat:message-received',
  StreamingStarted = 'chat:streaming-started',
  StreamingChunk = 'chat:streaming-chunk',
  StreamingCompleted = 'chat:streaming-completed',
  StreamingCancelled = 'chat:streaming-cancelled',

  /* AI Reasoning & Tools */
  ReasoningStarted = 'ai:reasoning-started',
  ReasoningStep = 'ai:reasoning-step',
  ReasoningCompleted = 'ai:reasoning-completed',
  ToolCall = 'ai:tool-call',
  ToolResult = 'ai:tool-result',

  /* Voice System */
  ListeningStarted = 'voice:listening-started',
  ListeningStopped = 'voice:listening-stopped',
  WakeWordDetected = 'voice:wakeword-detected',
  SpeechRecognized = 'voice:speech-recognized',
  SpeechFailed = 'voice:speech-failed',
  TTSStarted = 'voice:tts-started',
  TTSFinished = 'voice:tts-finished',

  /* Computer Vision */
  ScreenshotCaptured = 'vision:screenshot-captured',
  OCRCompleted = 'vision:ocr-completed',
  ObjectDetected = 'vision:object-detected',
  ScreenAnalyzed = 'vision:screen-analyzed',

  /* Systems Automation */
  CommandReceived = 'automation:command-received',
  CommandExecuting = 'automation:command-executing',
  CommandCompleted = 'automation:command-completed',
  CommandFailed = 'automation:command-failed',

  /* Browser Interactions */
  BrowserOpened = 'browser:opened',
  TabCreated = 'browser:tab-created',
  TabClosed = 'browser:tab-closed',
  NavigationCompleted = 'browser:navigation-completed',

  /* Cognitive Memory */
  MemorySaved = 'memory:saved',
  MemoryUpdated = 'memory:updated',
  MemoryDeleted = 'memory:deleted',
  MemoryRetrieved = 'memory:retrieved',

  /* Workflow & Agent Tasks */
  WorkflowStarted = 'workflow:started',
  WorkflowPaused = 'workflow:paused',
  WorkflowCompleted = 'workflow:completed',
  WorkflowFailed = 'workflow:failed',

  /* Plugins SDK */
  PluginLoaded = 'plugin:loaded',
  PluginEnabled = 'plugin:enabled',
  PluginDisabled = 'plugin:disabled',
  PluginError = 'plugin:error',

  /* Performance Telemetry */
  CPUUpdated = 'telemetry:cpu-updated',
  RAMUpdated = 'telemetry:ram-updated',
  GPUUpdated = 'telemetry:gpu-updated',
  FPSUpdated = 'telemetry:fps-updated',

  /* Logger Streams */
  Log = 'log:entry'
}

/**
 * Base Event Envelope schema for distributed event propagation.
 */
export interface SystemEvent<T> {
  readonly eventId: string;
  readonly type: SystemEventType;
  readonly timestamp: string;
  readonly source: string; // e.g. "electron_main", "fastapi", "react_client"
  readonly version: string; // e.g. "1.0"
  readonly agentId?: string; // Tracing for AI agent communication
  readonly pluginId?: string; // Tracing for plugin-raised events
  readonly payload: T;
}

// ==========================================
// 2. Event Payload Interfaces
// ==========================================

/* Application */
export interface AppStartedPayload { readonly appPath: string; }
export interface AppReadyPayload { readonly timestamp: string; }
export interface AppClosingPayload { readonly exitCode: number; }
export interface AppShutdownPayload { readonly cleanupDurationMs: number; }

/* Connection */
export interface ConnectedPayload { readonly clientId: string; readonly socketUrl: string; }
export interface DisconnectedPayload { readonly reason: string; readonly code: number; }
export interface ReconnectPayload { readonly retryCount: number; readonly delayMs: number; }
export interface HeartbeatPayload { readonly seq: number; }
export interface HealthPayload { readonly status: 'healthy' | 'degraded' | 'unhealthy'; readonly activeConnections: number; }

/* Chat */
export interface MessageSentPayload { readonly conversationId: string; readonly message: ChatMessage; }
export interface MessageReceivedPayload { readonly conversationId: string; readonly message: ChatMessage; }
export interface StreamingStartedPayload { readonly conversationId: string; readonly modelName: string; }
export interface StreamingChunkPayload { readonly textChunk: string; }
export interface StreamingCompletedPayload { readonly totalTokens: number; readonly completeText: string; }
export interface StreamingCancelledPayload { readonly reason: string; }

/* AI */
export interface ReasoningStartedPayload { readonly goal: string; readonly agentId: string; }
export interface ReasoningStepPayload { readonly step: ReasoningStep; }
export interface ReasoningCompletedPayload { readonly success: boolean; readonly finalResponse: string; }
export interface ToolCallPayload { readonly toolName: string; readonly args: Record<string, unknown>; }
export interface ToolResultPayload { readonly toolName: string; readonly success: boolean; readonly output?: string; }

/* Voice */
export interface ListeningStartedPayload { readonly micDevice: string; }
export interface ListeningStoppedPayload { readonly durationSec: number; }
export interface WakeWordDetectedPayload { readonly word: string; readonly confidence: number; }
export interface SpeechRecognizedPayload { readonly text: string; readonly language: string; }
export interface SpeechFailedPayload { readonly errorCode: string; readonly errorMessage: string; }
export interface TTSStartedPayload { readonly text: string; readonly voiceName: string; }
export interface TTSFinishedPayload { readonly durationMs: number; }

/* Vision */
export interface ScreenshotCapturedPayload { readonly imagePath: string; readonly resolution: readonly [number, number]; }
export interface OCRCompletedPayload { readonly itemsCount: number; readonly rawText: string; }
export interface ObjectDetectedPayload { readonly objectLabel: string; readonly coords: readonly [number, number]; }
export interface ScreenAnalyzedPayload { readonly layoutNodesCount: number; }

/* Automation */
export interface CommandReceivedPayload { readonly action: string; readonly args: Record<string, unknown>; }
export interface CommandExecutingPayload { readonly commandId: string; }
export interface CommandCompletedPayload { readonly commandId: string; readonly result: string; }
export interface CommandFailedPayload { readonly commandId: string; readonly error: string; }

/* Browser */
export interface BrowserOpenedPayload { readonly browserName: string; readonly processId: number; }
export interface TabCreatedPayload { readonly tabId: string; readonly initialUrl?: string; }
export interface TabClosedPayload { readonly tabId: string; }
export interface NavigationCompletedPayload { readonly url: string; readonly pageTitle: string; }

/* Memory */
export interface MemorySavedPayload { readonly id: string; readonly vectorId: string; }
export interface MemoryUpdatedPayload { readonly id: string; }
export interface MemoryDeletedPayload { readonly id: string; }
export interface MemoryRetrievedPayload { readonly itemsCount: number; }

/* Workflow */
export interface WorkflowStartedPayload { readonly workflowId: string; readonly workflowName: string; }
export interface WorkflowPausedPayload { readonly workflowId: string; }
export interface WorkflowCompletedPayload { readonly workflow: Workflow; }
export interface WorkflowFailedPayload { readonly workflowId: string; readonly error: string; }

/* Plugin */
export interface PluginLoadedPayload { readonly pluginId: string; readonly name: string; }
export interface PluginEnabledPayload { readonly pluginId: string; }
export interface PluginDisabledPayload { readonly pluginId: string; }
export interface PluginErrorPayload { readonly pluginId: string; readonly code: string; readonly message: string; }

/* Telemetry */
export interface CPUUpdatedPayload { readonly cpuLoadPercent: number; }
export interface RAMUpdatedPayload { readonly ramUsageBytes: number; }
export interface GPUUpdatedPayload { readonly gpuLoadPercent: number; }
export interface FPSUpdatedPayload { readonly currentFps: number; }

/* Log */
export interface LogPayload {
  readonly level: 'DEBUG' | 'INFO' | 'WARNING' | 'ERROR' | 'CRITICAL';
  readonly message: string;
  readonly context?: string;
  readonly stackTrace?: string;
}
