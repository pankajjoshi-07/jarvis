import { useState } from 'react'
import ProcessList from '../../components/widgets/ProcessList'
import Button from '../../components/common/Button'
import { Play, RotateCw } from 'lucide-react'

export default function AutomationPanel() {
  const [processes, setProcesses] = useState([
    { pid: 1024, name: 'explorer.exe', cpu_percent: 1.2, memory_percent: 0.8 },
    { pid: 2048, name: 'chrome.exe', cpu_percent: 12.5, memory_percent: 4.2 },
    { pid: 4096, name: 'aegis_backend.exe', cpu_percent: 0.5, memory_percent: 1.5 },
  ])

  const handleRefresh = () => {
    // Stub telemetry refresh
    setProcesses([
      ...processes,
      { pid: Math.floor(Math.random() * 8000), name: 'cmd.exe', cpu_percent: 0.1, memory_percent: 0.2 }
    ])
  }

  const handleKill = (pid: number) => {
    // Stub process killer
    setProcesses(processes.filter((p) => p.pid !== pid))
  }

  return (
    <div className="w-full h-full flex flex-col gap-6 max-w-4xl mx-auto">
      <div className="flex items-center justify-between">
        <div className="flex flex-col gap-1">
          <h1 className="font-outfit text-2xl font-bold text-white">Desktop Automation</h1>
          <p className="text-sm text-slate-400">Track active processes and test mouse automation sequences.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={handleRefresh}>
            <RotateCw className="w-4 h-4" />
            Refresh List
          </Button>
          <Button variant="primary">
            <Play className="w-4 h-4" />
            Test Sequence
          </Button>
        </div>
      </div>

      <div className="flex flex-col gap-4">
        <h2 className="text-lg font-outfit font-semibold text-white">Active System Tasks</h2>
        <ProcessList processes={processes} onKill={handleKill} />
      </div>
    </div>
  )
}
