/**
 * React UI Components TypeScript Definitions.
 */

export interface SystemProcess {
  pid: number
  name: string
  cpu_percent?: number
  memory_percent?: number
}

export interface ChatMessageStep {
  label: string
  status: 'success' | 'pending' | 'failed'
}

export interface ChatMessage {
  sender: 'user' | 'assistant'
  content: string
  steps?: ChatMessageStep[]
}

export interface SystemSettingsState {
  default_provider: 'openai' | 'ollama'
  openai_key?: string
  ollama_url?: string
}
