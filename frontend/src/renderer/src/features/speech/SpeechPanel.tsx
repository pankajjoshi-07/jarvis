import { useState } from 'react'
import Button from '../../components/common/Button'
import { Volume2, Play } from 'lucide-react'

export default function SpeechPanel() {
  const [ttsText, setTtsText] = useState('')
  const [activeVoice, setActiveVoice] = useState('en-US-EmmaMultilingualNeural')

  const handleTestTts = () => {
    if (!ttsText.trim()) return
    // Stub voice playback handler trigger
    console.log(`Synthesizing text: "${ttsText}" using voice: ${activeVoice}`)
  }

  return (
    <div className="w-full h-full flex flex-col gap-6 max-w-4xl mx-auto">
      <div className="flex flex-col gap-1">
        <h1 className="font-outfit text-2xl font-bold text-white">Speech and Synthesis</h1>
        <p className="text-sm text-slate-400">Configure language patterns and test text-to-speech characteristics.</p>
      </div>

      <div className="glass-panel p-6 rounded-xl flex flex-col gap-5">
        <div className="flex flex-col gap-2">
          <label className="text-sm font-semibold text-slate-300">Target Synthesizer Voice</label>
          <select
            value={activeVoice}
            onChange={(e) => setActiveVoice(e.target.value)}
            className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-slate-200 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all duration-200"
          >
            <option value="en-US-EmmaMultilingualNeural">Emma Multilingual Neural (Recommended)</option>
            <option value="en-US-BrianNeural">Brian Neural (Male)</option>
            <option value="en-GB-SoniaNeural">Sonia Neural (UK Female)</option>
          </select>
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-sm font-semibold text-slate-300">Speech Synthesis Test Editor</label>
          <textarea
            value={ttsText}
            onChange={(e) => setTtsText(e.target.value)}
            placeholder="Type text segments to convert to speech..."
            className="w-full h-32 px-4 py-2.5 bg-slate-900 border border-slate-700 rounded-lg text-slate-200 placeholder-slate-500 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none resize-none transition-all duration-200 text-sm"
          />
        </div>

        <div className="flex justify-end">
          <Button variant="primary" onClick={handleTestTts} disabled={!ttsText.trim()}>
            <Volume2 className="w-4 h-4" />
            Synthesize and Play
          </Button>
        </div>
      </div>
    </div>
  )
}
