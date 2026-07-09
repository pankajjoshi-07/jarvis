import { useState } from 'react'
import Button from '../../components/common/Button'
import Input from '../../components/common/Input'
import { Database, ShieldAlert, Cpu } from 'lucide-react'

export default function SettingsPanel() {
  const [provider, setProvider] = useState<'openai' | 'ollama'>('openai')
  const [apiKey, setApiKey] = useState('••••••••••••••••••••••••')
  const [model, setModel] = useState('gpt-4o')

  const handleSave = () => {
    // Stub save configuration parameters
    console.log('Saved settings parameters.')
  }

  return (
    <div className="w-full h-full flex flex-col gap-6 max-w-4xl mx-auto">
      <div className="flex flex-col gap-1">
        <h1 className="font-outfit text-2xl font-bold text-white">System Settings</h1>
        <p className="text-sm text-slate-400">Configure language models interfaces and local SQLite data.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* LLM configs card */}
        <div className="glass-panel p-6 rounded-xl flex flex-col gap-5">
          <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
            <Cpu className="text-indigo-400 w-5 h-5" />
            <h2 className="font-outfit font-semibold text-white">AI Provider Configuration</h2>
          </div>

          <div className="flex flex-col gap-2">
            <label className="text-sm font-semibold text-slate-300">Default Model Provider</label>
            <div className="flex gap-2">
              <button
                onClick={() => setProvider('openai')}
                className={`flex-1 py-2 rounded-lg text-sm font-medium transition-all duration-200 border outline-none ${
                  provider === 'openai'
                    ? 'bg-indigo-600/10 text-indigo-400 border-indigo-500'
                    : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'
                }`}
              >
                OpenAI (Cloud)
              </button>
              <button
                onClick={() => setProvider('ollama')}
                className={`flex-1 py-2 rounded-lg text-sm font-medium transition-all duration-200 border outline-none ${
                  provider === 'ollama'
                    ? 'bg-indigo-600/10 text-indigo-400 border-indigo-500'
                    : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'
                }`}
              >
                Ollama (Local)
              </button>
            </div>
          </div>

          {provider === 'openai' ? (
            <>
              <Input
                label="OpenAI API Key"
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
              />
              <Input
                label="Selected GPT Model"
                value={model}
                onChange={(e) => setModel(e.target.value)}
              />
            </>
          ) : (
            <>
              <Input label="Ollama Service Host" defaultValue="http://127.0.0.1:11434" />
              <Input label="Selected Local Model" defaultValue="llama3" />
            </>
          )}

          <div className="flex justify-end pt-2">
            <Button variant="primary" onClick={handleSave}>
              Save AI Settings
            </Button>
          </div>
        </div>

        {/* Database overrides */}
        <div className="glass-panel p-6 rounded-xl flex flex-col gap-5 justify-between">
          <div className="flex flex-col gap-5">
            <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
              <Database className="text-cyan-400 w-5 h-5" />
              <h2 className="font-outfit font-semibold text-white">Database & Vector Storage</h2>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Aegis AI operates local databases for configuration records and FAISS vector indices for semantic long-term memory. Use these functions to reset index parameters.
            </p>
          </div>

          <div className="flex flex-col gap-2 pt-4">
            <Button variant="secondary" className="w-full">
              Optimize SQLite Databases
            </Button>
            <Button variant="danger" className="w-full">
              <ShieldAlert className="w-4 h-4" />
              Reset FAISS Index Vectors
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
