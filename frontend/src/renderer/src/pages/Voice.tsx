import React from 'react'

/**
 * Enterprise Voice Settings Page.
 * Configures microphone thresholds, Voice Activity Detection, and TTS models characteristics.
 */
export default function Voice() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-1">
        <h1 className="font-outfit text-2xl font-bold text-white">Voice & Audio Matrix</h1>
        <p className="text-sm text-slate-400">Configure Wake-words and speech biometrics permissions settings.</p>
      </div>
      <div className="glass-panel p-6 rounded-xl flex flex-col gap-4 text-slate-300">
        <span className="font-semibold text-white">Wake Word Config: "Hey Aegis"</span>
        <span className="text-sm">VAD status: Idle</span>
      </div>
    </div>
  )
}
