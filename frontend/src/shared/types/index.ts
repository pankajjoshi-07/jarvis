import { ThemeMode, AgentState, AgentType, TaskStatus, WorkflowStatus } from '../enums/system'

/**
 * Window State dimensions and focus settings.
 */
export interface WindowState {
  readonly width: number;
  readonly height: number;
  readonly x: number;
  readonly y: number;
  readonly isMinimized: boolean;
  readonly isMaximized: boolean;
  readonly isFocused: boolean;
}

/**
 * User Preferences mapping theme and permission thresholds.
 */
export interface UserPreferences {
  readonly theme: ThemeMode;
  readonly locale: string;
  readonly enableVoiceActivation: boolean;
  readonly enableScreenAnalytics: boolean;
  readonly fallbackAIProvider: string;
  readonly autoStartOnBoot: boolean;
}

/**
 * Low-level performance parameters.
 */
export interface PerformanceMetrics {
  readonly cpuPercent: number;
  readonly memoryPercent: number;
  readonly memoryUsageBytes: number;
  readonly diskIoReadKbps: number;
  readonly diskIoWriteKbps: number;
}

/**
 * Process specifications telemetry metrics.
 */
export interface ProcessInfo {
  readonly pid: number;
  readonly name: string;
  readonly cpuUsage: number;
  readonly memoryUsageBytes: number;
}

/**
 * Relational entity items mapping semantic knowledge blocks.
 */
export interface MemoryEntry {
  readonly id: string;
  readonly vectorId: string;
  readonly content: string;
  readonly category: string;
  readonly timestamp: string;
  readonly associationIds: readonly string[];
}

/**
 * Reasoning step details compiled by planners.
 */
export interface ReasoningStep {
  readonly id: number;
  readonly agentName: string;
  readonly reasoning: string;
  readonly actionName: string;
  readonly actionArguments: Record<string, unknown>;
  readonly actionStatus: string;
  readonly actionResult?: string;
}

/**
 * Single dialogue item properties.
 */
export interface ChatMessage {
  readonly role: 'user' | 'assistant' | 'system';
  readonly content: string;
  readonly timestamp: string;
  readonly reasoningSteps?: readonly ReasoningStep[];
}

/**
 * Structured chat conversation sessions.
 */
export interface Conversation {
  readonly id: string;
  readonly title: string;
  readonly messages: readonly ChatMessage[];
}

/**
 * Operational details for active Reasoning Agents.
 */
export interface Agent {
  readonly id: string;
  readonly name: string;
  readonly role: AgentType;
  readonly status: AgentState;
  readonly activeTaskId?: string;
}

/**
 * Atomic tasks executed by agents.
 */
export interface Task {
  readonly id: string;
  readonly description: string;
  readonly status: TaskStatus;
  readonly result?: string;
}

/**
 * Sequential tasks workflows.
 */
export interface Workflow {
  readonly id: string;
  readonly name: string;
  readonly tasks: readonly Task[];
  readonly status: WorkflowStatus;
}
