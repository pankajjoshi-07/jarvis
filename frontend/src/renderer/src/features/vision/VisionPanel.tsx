import { useState } from 'react'
import Button from '../../components/common/Button'
import OCRViewer from '../../components/widgets/OCRViewer'
import { Camera, Scan } from 'lucide-react'

export default function VisionPanel() {
  const [screenshotUrl, setScreenshotUrl] = useState<string | undefined>(undefined)
  const [ocrItems, setOcrItems] = useState<any[]>([])

  const handleCapture = () => {
    // Stub capture: yields dummy coordinates boxes
    setScreenshotUrl('https://picsum.photos/800/450') // Stub URL representation
    setOcrItems([
      { text: 'System', confidence: 0.97, box: { x_min: 5, y_min: 5, x_max: 15, y_max: 15 } },
      { text: 'Network', confidence: 0.94, box: { x_min: 20, y_min: 5, x_max: 32, y_max: 15 } },
    ])
  }

  return (
    <div className="w-full h-full flex flex-col gap-6 max-w-4xl mx-auto">
      <div className="flex items-center justify-between">
        <div className="flex flex-col gap-1">
          <h1 className="font-outfit text-2xl font-bold text-white">Vision and OCR</h1>
          <p className="text-sm text-slate-400">Perform screen coordinates inspections using OCR character matches.</p>
        </div>
        <Button variant="primary" onClick={handleCapture}>
          <Camera className="w-4 h-4" />
          Capture Screen
        </Button>
      </div>

      <div className="flex flex-col gap-4">
        <h2 className="text-lg font-outfit font-semibold text-white">Live OCR Coordinates Canvas</h2>
        <OCRViewer screenshotUrl={screenshotUrl} ocrItems={ocrItems} />
      </div>
    </div>
  )
}
