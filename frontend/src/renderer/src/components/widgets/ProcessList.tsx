interface ProcessItem {
  pid: number
  name: string
  cpu_percent?: number
  memory_percent?: number
}

interface ProcessListProps {
  processes: ProcessItem[]
  onKill: (pid: number) => void
}

export default function ProcessList({ processes, onKill }: ProcessListProps) {
  return (
    <div className="w-full bg-slate-900/50 rounded-lg border border-slate-800 overflow-hidden">
      <table className="w-full text-left border-collapse text-sm">
        <thead>
          <tr className="border-b border-slate-800 bg-slate-900/80 text-slate-400 font-medium">
            <th className="p-3">PID</th>
            <th className="p-3">Process Name</th>
            <th className="p-3">CPU %</th>
            <th className="p-3">RAM %</th>
            <th className="p-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/60">
          {processes.length === 0 ? (
            <tr>
              <td colSpan={5} className="p-4 text-center text-slate-500">
                No Processes Trace Telemetry Data
              </td>
            </tr>
          ) : (
            processes.map((proc) => (
              <tr key={proc.pid} className="hover:bg-slate-800/20 text-slate-300">
                <td className="p-3 font-mono">{proc.pid}</td>
                <td className="p-3 font-medium text-slate-200">{proc.name}</td>
                <td className="p-3">{proc.cpu_percent ?? '0.0'}%</td>
                <td className="p-3">{proc.memory_percent ?? '0.0'}%</td>
                <td className="p-3 text-right">
                  <button
                    onClick={() => onKill(proc.pid)}
                    className="text-rose-500 hover:text-rose-400 hover:bg-rose-500/10 px-2 py-1 rounded transition-all outline-none"
                  >
                    Kill Process
                  </button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}
