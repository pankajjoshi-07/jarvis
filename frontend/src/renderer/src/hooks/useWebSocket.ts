import { useEffect, useState, useRef } from 'react'

export function useWebSocket(url: string) {
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<unknown | null>(null)
  const socketRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    // Stub implementation to safely capture hooks parameters
    console.log(`Connecting WebSocket client to: ${url}`)
    setIsConnected(true)

    return () => {
      console.log(`Closing connection: ${url}`)
    }
  }, [url])

  const sendMessage = (message: unknown) => {
    console.log(`Sending WebSocket payload:`, message)
  }

  return { isConnected, lastMessage, sendMessage }
}
