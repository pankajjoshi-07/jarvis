import { create } from 'zustand'

interface AutomationTask {
  id: string
  name: string
  trigger: string
  status: 'idle' | 'running' | 'success' | 'failed'
}

interface AutomationStore {
  tasks: AutomationTask[]
  isRunning: boolean
  addTask: (task: AutomationTask) => void
  setRunning: (running: boolean) => void
  updateTaskStatus: (id: string, status: AutomationTask['status']) => void
}

export const automationStore = create<AutomationStore>((set) => ({
  tasks: [],
  isRunning: false,
  addTask: (task) => set((state) => ({ tasks: [...state.tasks, task] })),
  setRunning: (running) => set({ isRunning: running }),
  updateTaskStatus: (id, status) =>
    set((state) => ({
      tasks: state.tasks.map((task) => (task.id === id ? { ...task, status } : task)),
    })),
}))
