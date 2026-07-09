import { useState } from 'react'
import Layout from './components/common/Layout'
import ChatPanel from './features/chat/ChatPanel'
import AutomationPanel from './features/automation/AutomationPanel'
import SpeechPanel from './features/speech/SpeechPanel'
import VisionPanel from './features/vision/VisionPanel'
import SettingsPanel from './features/settings/SettingsPanel'

export default function App() {
  const [activeTab, setActiveTab] = useState<'chat' | 'automation' | 'speech' | 'vision' | 'settings'>('chat')

  const renderActiveView = () => {
    switch (activeTab) {
      case 'chat':
        return <ChatPanel />
      case 'automation':
        return <AutomationPanel />
      case 'speech':
        return <SpeechPanel />
      case 'vision':
        return <VisionPanel />
      case 'settings':
        return <SettingsPanel />
      default:
        return <ChatPanel />
    }
  }

  return (
    <Layout activeTab={activeTab} setActiveTab={setActiveTab}>
      <div className="w-full h-full p-6 overflow-y-auto">
        {renderActiveView()}
      </div>
    </Layout>
  )
}
