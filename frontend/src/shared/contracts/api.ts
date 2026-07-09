import type {
  AuthRequestDto,
  AuthResponseDto,
  ChatRequestDto,
  ChatResponseDto,
  SettingsUpdateDto,
  TelemetryDto,
  HealthCheckDto,
  AutomationRequestDto,
  AutomationResultDto,
  DtoEnvelope
} from '../dto/requests';
import type { Theme } from '../types';

/**
 * Interface contract representing the REST API Client wrapper.
 * Guarantees standard method signatures across React Client and future mobile/SDK platforms.
 */
export interface IAgiApiClient {
  login(request: DtoEnvelope<AuthRequestDto>): Promise<DtoEnvelope<AuthResponseDto>>;
  sendChatMessage(request: DtoEnvelope<ChatRequestDto>): Promise<DtoEnvelope<ChatResponseDto>>;
  updateSettings(request: DtoEnvelope<SettingsUpdateDto>): Promise<DtoEnvelope<boolean>>;
  getHealthStatus(): Promise<DtoEnvelope<HealthCheckDto>>;
  triggerAutomation(request: DtoEnvelope<AutomationRequestDto>): Promise<DtoEnvelope<AutomationResultDto>>;
}

/**
 * Interface contract for WebSocket connection services.
 */
export interface IWebSocketService {
  connect(url: string): void;
  disconnect(): void;
  sendEvent(channel: string, payload: unknown): void;
  onEvent(channel: string, callback: (payload: unknown) => void): void;
}

/**
 * Interface contract representing the IPC Bridge api exposed via Electron Preload.
 */
export interface IElectronAPI {
  toggleWindow(): Promise<void>;
  minimizeWindow(): Promise<void>;
  maximizeWindow(): Promise<void>;
  closeWindow(): Promise<void>;
  getTheme(): Promise<Theme>;
  setTheme(theme: Theme): Promise<void>;
  getSystemStats(): Promise<TelemetryDto>;
  launchApp(filepath: string): Promise<number>;
  killProcess(pid: number): Promise<boolean>;
  triggerScreenshot(): Promise<string>;
  onWebSocketEvent(callback: (channel: string, payload: unknown) => void): void;
}
