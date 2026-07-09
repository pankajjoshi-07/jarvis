import { create } from 'zustand'

interface Step {
  label: string
  status: 'success' | 'pending' | 'failed'
}

interface Message {
  sender: 'user' | 'assistant'
  content: string
  steps?: Step[]
}

interface ChatStore {
  messages: Message[]
  isListening: boolean
  isSpeaking: boolean
  addMessage: (message: Message) => void
  setListening: (listening: boolean) => void
  setSpeaking: (speaking: boolean) => void
  clearChat: () => void
}

export const chatStore = create<ChatStore>((set) => ({
  messages: [],
  isListening: false,
  isSpeaking: false,
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  setListening: (listening) => set({ isListening: listening }),
  setSpeaking: (speaking) => set({ isSpeaking: speaking }),
  clearChat: () => set({ messages: [] }),
}))
