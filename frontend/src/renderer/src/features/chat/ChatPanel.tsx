import { useState } from 'react'
import { Send, Mic, MicOff } from 'lucide-react'
import { chatStore } from '../../store/chatStore'
import MessageItem from './MessageItem'
import AudioVisualizer from '../../components/widgets/AudioVisualizer'

export default function ChatPanel() {
  const { messages, isListening, isSpeaking, addMessage, setListening } = chatStore()
  const [input, setInput] = useState('')

  const handleSend = () => {
    if (!input.trim()) return
    addMessage({ sender: 'user', content: input })
    setInput('')

    // Stub agent response trigger
    setTimeout(() => {
      addMessage({
        sender: 'assistant',
        content: `I received your command. I will run a plan (Stub execution).`,
        steps: [
          { label: 'Capture active desktop snapshot', status: 'success' },
          { label: 'Click coordinate element match', status: 'pending' },
        ],
      })
    }, 1000)
  }

  const toggleMic = () => {
    setListening(!isListening)
  }

  return (
    <div className="w-full h-full flex flex-col justify-between max-w-4xl mx-auto gap-4">
      {/* Dialogue headers */}
      <div className="flex flex-col gap-1">
        <h1 className="font-outfit text-2xl font-bold text-white">Natural Conversation</h1>
        <p className="text-sm text-slate-400">Interact with Aegis AI using voice or keyboard directives.</p>
      </div>

      {/* Messages stream */}
      <div className="flex-1 overflow-y-auto pr-2 flex flex-col gap-4 min-h-[300px]">
        {messages.length === 0 ? (
          <div className="m-auto text-center flex flex-col gap-3">
            <span className="text-slate-500 text-sm">No conversation history. Send a query below to start.</span>
          </div>
        ) : (
          messages.map((msg, idx) => <MessageItem key={idx} message={msg} />)
        )}
      </div>

      {/* Mic audio viz */}
      {(isListening || isSpeaking) && (
        <div className="py-2">
          <AudioVisualizer isListening={isListening} isSpeaking={isSpeaking} />
        </div>
      )}

      {/* Editor footer */}
      <div className="flex items-center gap-3 bg-slate-900 border border-slate-700 rounded-xl px-4 py-2.5 focus-within:border-indigo-500 transition-all duration-200">
        <button
          onClick={toggleMic}
          className={`p-2 rounded-lg transition-all outline-none ${
            isListening ? 'bg-cyan-500/10 text-cyan-400' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
        </button>

        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder={isListening ? 'Listening to voice commands...' : 'Type message here...'}
          disabled={isListening}
          className="flex-1 bg-transparent border-none text-slate-200 placeholder-slate-500 outline-none text-sm"
        />

        <button
          onClick={handleSend}
          disabled={!input.trim()}
          className="p-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white disabled:opacity-40 disabled:hover:bg-indigo-600 transition-all outline-none"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}
