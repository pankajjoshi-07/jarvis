import React from 'react'

/**
 * Enterprise Developer Shell Console Page.
 * Offers testing consoles for running code segments, executing git commands, and tracing shell stdin/stdout.
 */
export default function Developer() {
  return (
    <div className="flex flex-col gap-6 h-full">
      <div className="flex flex-col gap-1">
        <h1 className="font-outfit text-2xl font-bold text-white">Developer Sandbox Shell</h1>
        <p className="text-sm text-slate-400">Evaluate script modules and execute git tasks directly inside sandboxed shells.</p>
      </div>
      <div className="flex-1 glass-panel p-4 font-mono text-xs text-slate-400 rounded-xl bg-slate-950 overflow-y-auto">
        $ aegis-sdk init --enterprise
      </div>
    </div>
  )
}
