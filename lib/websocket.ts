/**
 * WebSocket utility for real-time communication with the backend
 */

export interface EmotionData {
  type: 'emotion'
  emotion: string
  timestamp: string
}

export interface FocusAlertData {
  type: 'focus_alert'
  session_id: string
  message: string
  timestamp: string
}

export interface SessionUpdateData {
  type: 'session_update'
  session_id: string
  engagement: {
    active: number
    passive: number
    distracted: number
  }
  gaze_tracking: {
    focused: number
    unfocused: number
  }
  focus_alerts: number
  timestamp: string
}

export type WebSocketMessage = EmotionData | FocusAlertData | SessionUpdateData

export class WebSocketManager {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private listeners: Map<string, Set<(data: any) => void>> = new Map()

  constructor(private url: string) {}

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(this.url)
        
        this.ws.onopen = () => {
          console.log('WebSocket connected')
          this.reconnectAttempts = 0
          resolve()
        }
        
        this.ws.onmessage = (event) => {
          try {
            const data: WebSocketMessage = JSON.parse(event.data)
            this.handleMessage(data)
          } catch (error) {
            console.error('Error parsing WebSocket message:', error)
          }
        }
        
        this.ws.onclose = () => {
          console.log('WebSocket disconnected')
          this.attemptReconnect()
        }
        
        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error)
          reject(error)
        }
      } catch (error) {
        reject(error)
      }
    })
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`)
      
      setTimeout(() => {
        this.connect().catch(() => {
          // Reconnection failed, will try again
        })
      }, this.reconnectDelay * this.reconnectAttempts)
    } else {
      console.error('Max reconnection attempts reached')
    }
  }

  private handleMessage(data: WebSocketMessage): void {
    const listeners = this.listeners.get(data.type)
    if (listeners) {
      listeners.forEach(callback => callback(data))
    }
  }

  addEventListener(type: string, callback: (data: any) => void): void {
    if (!this.listeners.has(type)) {
      this.listeners.set(type, new Set())
    }
    this.listeners.get(type)!.add(callback)
  }

  removeEventListener(type: string, callback: (data: any) => void): void {
    const listeners = this.listeners.get(type)
    if (listeners) {
      listeners.delete(callback)
    }
  }

  send(data: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    } else {
      console.warn('WebSocket is not connected')
    }
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
    this.listeners.clear()
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }
}

// Singleton instance for the main WebSocket connection
export const mainWebSocket = new WebSocketManager('ws://localhost:8000/ws')

// Utility function to create session-specific WebSocket
export const createSessionWebSocket = (sessionId: string): WebSocketManager => {
  return new WebSocketManager(`ws://localhost:8000/ws/${sessionId}`)
}
