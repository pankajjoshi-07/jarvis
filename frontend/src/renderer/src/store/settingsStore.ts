import { create } from 'zustand'

interface SettingsStore {
  apiBaseUrl: string
  wsBaseUrl: string
  activeTheme: 'dark' | 'light'
  setApiBaseUrl: (url: string) => void
  setWsBaseUrl: (url: string) => void
  setTheme: (theme: 'dark' | 'light') => void
}

export const settingsStore = create<SettingsStore>((set) => ({
  apiBaseUrl: 'http://127.0.0.1:8000/api/v1',
  wsBaseUrl: 'ws://127.0.0.1:8000/ws',
  activeTheme: 'dark',
  setApiBaseUrl: (url) => set({ apiBaseUrl: url }),
  setWsBaseUrl: (url) => set({ wsBaseUrl: url }),
  setTheme: (theme) => set({ activeTheme: theme }),
}))
