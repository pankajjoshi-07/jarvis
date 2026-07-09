import { motion } from 'framer-motion'

interface AudioVisualizerProps {
  isListening: boolean
  isSpeaking: boolean
}

export default function AudioVisualizer({ isListening, isSpeaking }: AudioVisualizerProps) {
  // Wave bars counts
  const bars = Array.from({ length: 15 }, (_, i) => i)

  return (
    <div className="flex items-center justify-center gap-1.5 h-16 w-full">
      {bars.map((bar) => {
        // Compute animation values based on state parameters
        const isAnimated = isListening || isSpeaking
        const delay = bar * 0.08
        const duration = isListening ? 0.6 : 0.8
        const color = isListening ? 'bg-cyan-500' : isSpeaking ? 'bg-indigo-500' : 'bg-slate-700'

        return (
          <motion.div
            key={bar}
            animate={
              isAnimated
                ? { height: [12, 48, 12] }
                : { height: 12 }
            }
            transition={{
              repeat: Infinity,
              duration: duration,
              delay: delay,
              ease: 'easeInOut',
            }}
            className={`w-1 rounded-full ${color}`}
          />
        )
      })}
    </div>
  )
}
