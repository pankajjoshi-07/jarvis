import { CheckCircle2, Circle } from 'lucide-react'

interface Step {
  label: string
  status: 'success' | 'pending' | 'failed'
}

interface Message {
  sender: 'user' | 'assistant'
  content: string
  steps?: Step[]
}

interface MessageItemProps {
  message: Message
}

export default function MessageItem({ message }: MessageItemProps) {
  const isUser = message.sender === 'user'

  return (
    <div className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[75%] rounded-xl px-4 py-3 shadow-md flex flex-col gap-2 ${
          isUser
            ? 'bg-indigo-600 text-white rounded-br-none'
            : 'bg-slate-800 text-slate-200 border border-slate-700 rounded-bl-none'
        }`}
      >
        <span className="text-sm font-medium leading-relaxed">{message.content}</span>

        {/* Dynamic AI planner steps visual checklists */}
        {message.steps && message.steps.length > 0 && (
          <div className="mt-2.5 pt-2.5 border-t border-slate-700 flex flex-col gap-2">
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Execution Planner Steps
            </span>
            <div className="flex flex-col gap-1.5">
              {message.steps.map((step, idx) => (
                <div key={idx} className="flex items-center gap-2 text-xs">
                  {step.status === 'success' ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                  ) : (
                    <Circle className="w-4 h-4 text-slate-500" />
                  )}
                  <span className={step.status === 'success' ? 'text-slate-300' : 'text-slate-500'}>
                    {step.label}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
