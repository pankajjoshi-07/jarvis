/**
 * Aegis AI Enterprise Data Transfer Objects (DTO) Layer.
 * Defines the public contract for request and response envelopes across Electron IPC,
 * REST APIs, WebSockets, and third-party plugin integrations.
 */

// ==========================================
// 1. Common DTO Envelope & Metadata
// ==========================================

/**
 * Standard Envelope wrapping all API and WebSocket payloads to ensure consistent tracing.
 */
export interface DtoEnvelope<T> {
  readonly requestId: string;
  readonly timestamp: string;
  readonly source: string; // e.g. "renderer", "main", "api", "mobile"
  readonly version: string; // e.g. "1.0"
  readonly metadata?: Record<string, unknown>;
  readonly payload: T;
}

/** Pagination parameters. */
export interface PaginationDto {
  readonly page: number;
  readonly limit: number;
  readonly totalCount?: number;
}

/** Standard query search payload. */
export interface SearchDto {
  readonly query: string;
  readonly filters?: Record<string, unknown>;
}

// ==========================================
// 2. Authentication DTOs
// ==========================================

export interface AuthRequestDto {
  readonly passkey: string;
}

export interface AuthResponseDto {
  readonly authenticated: boolean;
  readonly token: string;
  readonly expiresAt: string;
}

// ==========================================
// 3. Chat & Conversation DTOs
// ==========================================

export interface ChatRequestDto {
  readonly conversationId: string;
  readonly prompt: string;
  readonly systemPromptOverride?: string;
}

export interface ChatResponseDto {
  readonly conversationId: string;
  readonly completionText: string;
  readonly status: 'completed' | 'generating';
}

export interface ConversationDto {
  readonly id: string;
  readonly title: string;
  readonly createdAt: string;
  readonly lastActiveAt: string;
}

// ==========================================
// 4. AI Completion & Stream DTOs
// ==========================================

export interface CompletionRequestDto {
  readonly prompt: string;
  readonly temperature?: number;
  readonly maxTokens?: number;
}

export interface CompletionResponseDto {
  readonly text: string;
  readonly usage: {
    readonly promptTokens: number;
    readonly completionTokens: number;
    readonly totalTokens: number;
  };
}

export interface StreamChunkDto {
  readonly textChunk: string;
  readonly stepIndex?: number;
  readonly isFinal: boolean;
}

// ==========================================
// 5. Voice Input & Output DTOs
// ==========================================

export interface VoiceInputDto {
  readonly audioFormat: string;
  readonly audioBase64: string;
  readonly runTranscription: boolean;
}

export interface VoiceOutputDto {
  readonly textToSynthesize: string;
  readonly voiceName?: string;
  readonly speedRate?: string;
}

// ==========================================
// 6. Vision & OCR DTOs
// ==========================================

export interface VisionAnalysisRequestDto {
  readonly captureType: 'full' | 'region';
  readonly cropBounds?: readonly [number, number, number, number];
}

export interface OcrResultDto {
  readonly text: string;
  readonly confidence: number;
  readonly box: {
    readonly x_min: number;
    readonly y_min: number;
    readonly x_max: number;
    readonly y_max: number;
  };
}

export interface VisionAnalysisResponseDto {
  readonly screenshotPath: string;
  readonly ocrDetections: readonly OcrResultDto[];
}

// ==========================================
// 7. Automation DTOs
// ==========================================

export interface AutomationRequestDto {
  readonly actionType: 'click' | 'type' | 'hotkey' | 'focus';
  readonly targetCoordinates?: readonly [number, number];
  readonly textValue?: string;
  readonly hotkeyCombo?: readonly string[];
}

export interface AutomationResultDto {
  readonly success: boolean;
  readonly executionTimeMs: number;
  readonly screenshotRef?: string;
  readonly errorMessage?: string;
}

// ==========================================
// 8. Workflow & Task DTOs
// ==========================================

export interface WorkflowExecutionRequestDto {
  readonly name: string;
  readonly steps: readonly {
    readonly stepId: number;
    readonly action: string;
    readonly params: Record<string, unknown>;
  }[];
}

export interface WorkflowExecutionResponseDto {
  readonly workflowId: string;
  readonly status: 'success' | 'failed' | 'running';
  readonly completedStepsCount: number;
}

export interface TaskExecutionRequestDto {
  readonly taskDescription: string;
  readonly timeoutSeconds?: number;
}

export interface TaskExecutionResponseDto {
  readonly taskId: string;
  readonly status: 'pending' | 'completed' | 'failed';
  readonly output?: string;
}

// ==========================================
// 9. Memory Search & Insert DTOs
// ==========================================

export interface MemorySearchRequestDto {
  readonly query: string;
  readonly similarityThreshold?: number;
  readonly categoryFilter?: string;
}

export interface MemorySearchResponseDto {
  readonly memoryId: string;
  readonly content: string;
  readonly score: number;
  readonly timestamp: string;
}

export interface MemoryInsertRequestDto {
  readonly content: string;
  readonly category: string;
  readonly associations?: readonly string[];
}

// ==========================================
// 10. Plugin Load & Execute DTOs
// ==========================================

export interface PluginLoadDto {
  readonly pluginPath: string;
}

export interface PluginExecuteDto {
  readonly pluginId: string;
  readonly actionName: string;
  readonly arguments: Record<string, unknown>;
}

// ==========================================
// 11. Settings Update DTO
// ==========================================

export interface SettingsUpdateDto {
  readonly apiHost?: string;
  readonly apiPort?: number;
  readonly defaultAIProvider?: 'openai' | 'ollama';
  readonly openaiApiKey?: string;
  readonly easyocrGpuEnabled?: boolean;
}

// ==========================================
// 12. Telemetry & Health Check DTOs
// ==========================================

export interface TelemetryDto {
  readonly cpuLoadPercent: number;
  readonly ramUsageBytes: number;
  readonly activeConnections: number;
}

export interface HealthCheckDto {
  readonly status: 'healthy' | 'degraded' | 'critical';
  readonly databaseConnected: boolean;
  readonly version: string;
}

// ==========================================
// 13. File, Browser, and Coding Operations DTOs
// ==========================================

export interface FileOperationDto {
  readonly operation: 'read' | 'write' | 'delete';
  readonly filePath: string;
  readonly writeData?: string;
}

export interface BrowserOperationDto {
  readonly action: 'navigate' | 'click' | 'extract';
  readonly url?: string;
  readonly selector?: string;
}

export interface CodingOperationDto {
  readonly action: 'run_python' | 'git_clone' | 'terminal_cmd';
  readonly pythonScript?: string;
  readonly repoUrl?: string;
  readonly commandString?: string;
}
