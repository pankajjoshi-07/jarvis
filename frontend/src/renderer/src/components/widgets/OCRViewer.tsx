import { useState } from 'react'

interface OCRItem {
  text: string
  confidence: number
  box: {
    x_min: number
    y_min: number
    x_max: number
    y_max: number
  }
}

interface OCRViewerProps {
  screenshotUrl?: string
  ocrItems: OCRItem[]
}

export default function OCRViewer({ screenshotUrl, ocrItems }: OCRViewerProps) {
  const [selectedItem, setSelectedItem] = useState<OCRItem | null>(null)

  return (
    <div className="relative w-full aspect-video bg-slate-950 rounded-lg overflow-hidden border border-slate-800">
      {screenshotUrl ? (
        <img src={screenshotUrl} alt="Screen Preview" className="w-full h-full object-contain" />
      ) : (
        <div className="absolute inset-0 flex items-center justify-center text-slate-500 text-sm">
          No Screen Capture Captured
        </div>
      )}

      {/* Render absolute overlays of coordinates boxes */}
      {screenshotUrl &&
        ocrItems.map((item, idx) => {
          const { x_min, y_min, x_max, y_max } = item.box
          // Coordinates mappings stubs: assuming 100% dimensions fit
          const style = {
            left: `${x_min}%`,
            top: `${y_min}%`,
            width: `${x_max - x_min}%`,
            height: `${y_max - y_min}%`,
          }

          return (
            <div
              key={idx}
              style={style}
              onClick={() => setSelectedItem(item)}
              className="absolute border border-cyan-500/40 hover:border-cyan-400 bg-cyan-500/10 hover:bg-cyan-500/20 cursor-pointer transition-all"
              title={item.text}
            />
          )
        })}

      {selectedItem && (
        <div className="absolute bottom-4 left-4 p-3 bg-slate-900/90 border border-slate-700 rounded-lg shadow-xl text-xs flex flex-col gap-1 max-w-[250px] z-10">
          <span className="font-semibold text-cyan-400">OCR Selection Detail</span>
          <span className="text-slate-200">Text: "{selectedItem.text}"</span>
          <span className="text-slate-400">Confidence: {(selectedItem.confidence * 100).toFixed(1)}%</span>
        </div>
      )}
    </div>
  )
}
