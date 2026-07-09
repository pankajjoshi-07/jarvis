import React from 'react'
import { MessageSquare, Cpu, Volume2, Eye, Settings, Terminal } from 'lucide-react'

interface LayoutProps {
  children: React.ReactNode
  activeTab: 'chat' | 'automation' | 'speech' | 'vision' | 'settings'
  setActiveTab: (tab: 'chat' | 'automation' | 'speech' | 'vision' | 'settings') => void
}

export default function Layout({ children, activeTab, setActiveTab }: LayoutProps) {
  const menuItems = [
    { id: 'chat', label: 'Aegis AI Chat', icon: MessageSquare },
    { id: 'automation', label: 'OS Automation', icon: Cpu },
    { id: 'speech', label: 'Speech & Audio', icon: Volume2 },
    { id: 'vision', label: 'Vision & OCR', icon: Eye },
    { id: 'settings', label: 'Settings', icon: Settings },
  ] as const

  return (
    <div className="w-screen h-screen flex bg-background text-slate-100 overflow-hidden font-sans">
      {/* Sidebar navigation */}
      <aside className="w-64 border-r border-slate-800 bg-[#0E1524] flex flex-col justify-between py-6">
        <div>
          <div className="px-6 mb-8 flex items-center gap-3">
            <Terminal className="text-indigo-500 w-7 h-7" />
            <span className="font-outfit text-xl font-bold tracking-wider text-white">AEGIS AI</span>
          </div>
          <nav className="flex flex-col gap-1 px-3">
            {menuItems.map((item) => {
              const Icon = item.icon
              const isActive = activeTab === item.id
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center gap-3.5 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 outline-none ${
                    isActive
                      ? 'bg-indigo-600/10 text-indigo-400 border-l-4 border-indigo-500'
                      : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-200'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  {item.label}
                </button>
              )
            })}
          </nav>
        </div>
        <div className="px-6 text-xs text-slate-500 font-medium">
          Aegis AI Core v1.0.0
        </div>
      </aside>

      {/* Main panel layout area */}
      <main className="flex-1 flex flex-col h-full bg-[#0B0F19] overflow-hidden">
        {children}
      </main>
    </div>
  )
}
