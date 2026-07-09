type MessageListener = (payload: unknown) => void

class WebSocketService {
  private socket: WebSocket | null = null
  private listeners: Map<string, Set<MessageListener>> = new Map()

  connect(url: string) {
    if (this.socket) {
      this.socket.close()
    }

    this.socket = new WebSocket(url)

    this.socket.onopen = () => {
      console.log('WebSocket client connected to server.')
    }

    this.socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        const eventType = data.type
        if (eventType) {
          this.triggerListeners(eventType, data.payload)
        }
      } catch (e) {
        console.error('Error parsing WebSocket message content:', e)
      }
    }

    this.socket.onclose = () => {
      console.log('WebSocket connection closed.')
    }
  }

  subscribe(eventType: string, listener: MessageListener) {
    if (!this.listeners.has(eventType)) {
      this.listeners.set(eventType, new Set())
    }
    this.listeners.get(eventType)?.add(listener)
  }

  unsubscribe(eventType: string, listener: MessageListener) {
    this.listeners.get(eventType)?.delete(listener)
  }

  send(eventType: string, payload: unknown) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({ type: eventType, payload }))
    } else {
      console.warn('WebSocket is not open. Payload could not be sent.')
    }
  }

  private triggerListeners(eventType: string, payload: unknown) {
    this.listeners.get(eventType)?.forEach((listener) => {
      try {
        listener(payload)
      } catch (e) {
        console.error(`Error executing listener for ${eventType}:`, e)
      }
    })
  }
}

// Global WebSocket Service client singleton
export const wsService = new WebSocketService()
