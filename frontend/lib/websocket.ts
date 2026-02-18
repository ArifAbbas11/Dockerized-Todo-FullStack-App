/**
 * WebSocket Client for Real-Time Task Updates
 *
 * Manages WebSocket connection to receive real-time task events.
 */

import { useEffect, useRef, useCallback } from 'react';

export type TaskEventType = 'task.created' | 'task.updated' | 'task.completed' | 'task.deleted';

export interface TaskEvent {
  type: 'task_event';
  event_type: TaskEventType;
  event_id: string;
  timestamp: string;
  data: any;
}

export interface WebSocketMessage {
  type: 'connected' | 'task_event' | 'notification' | 'system' | 'pong';
  message?: string;
  event_type?: TaskEventType;
  event_id?: string;
  timestamp?: string;
  data?: any;
  user_id?: string;
}

export interface WebSocketClientOptions {
  url: string;
  token: string;
  onMessage?: (message: WebSocketMessage) => void;
  onTaskEvent?: (event: TaskEvent) => void;
  onConnect?: () => void;
  onDisconnect?: () => void;
  onError?: (error: Event) => void;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
}

export class WebSocketClient {
  private ws: WebSocket | null = null;
  private url: string;
  private token: string;
  private options: WebSocketClientOptions;
  private reconnectAttempts = 0;
  private reconnectTimer: NodeJS.Timeout | null = null;
  private pingInterval: NodeJS.Timeout | null = null;
  private isIntentionallyClosed = false;

  constructor(options: WebSocketClientOptions) {
    this.url = options.url;
    this.token = options.token;
    this.options = {
      reconnectInterval: 3000,
      maxReconnectAttempts: 10,
      ...options,
    };
  }

  /**
   * Connect to WebSocket server
   */
  connect(): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected');
      return;
    }

    this.isIntentionallyClosed = false;

    try {
      const wsUrl = `${this.url}?token=${this.token}`;
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = this.handleOpen.bind(this);
      this.ws.onmessage = this.handleMessage.bind(this);
      this.ws.onerror = this.handleError.bind(this);
      this.ws.onclose = this.handleClose.bind(this);

      console.log('WebSocket connecting...');
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      this.scheduleReconnect();
    }
  }

  /**
   * Disconnect from WebSocket server
   */
  disconnect(): void {
    this.isIntentionallyClosed = true;
    this.stopPing();
    this.clearReconnectTimer();

    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }

    console.log('WebSocket disconnected');
  }

  /**
   * Send message to server
   */
  send(message: string): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(message);
    } else {
      console.warn('WebSocket not connected, cannot send message');
    }
  }

  /**
   * Check if WebSocket is connected
   */
  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  private handleOpen(): void {
    console.log('WebSocket connected');
    this.reconnectAttempts = 0;
    this.startPing();

    if (this.options.onConnect) {
      this.options.onConnect();
    }
  }

  private handleMessage(event: MessageEvent): void {
    try {
      const message: WebSocketMessage = JSON.parse(event.data);

      // Handle different message types
      if (message.type === 'task_event' && this.options.onTaskEvent) {
        this.options.onTaskEvent(message as TaskEvent);
      }

      if (this.options.onMessage) {
        this.options.onMessage(message);
      }
    } catch (error) {
      console.error('Error parsing WebSocket message:', error);
    }
  }

  private handleError(event: Event): void {
    console.error('WebSocket error:', event);

    if (this.options.onError) {
      this.options.onError(event);
    }
  }

  private handleClose(): void {
    console.log('WebSocket closed');
    this.stopPing();

    if (this.options.onDisconnect) {
      this.options.onDisconnect();
    }

    // Attempt to reconnect if not intentionally closed
    if (!this.isIntentionallyClosed) {
      this.scheduleReconnect();
    }
  }

  private scheduleReconnect(): void {
    if (this.reconnectAttempts >= (this.options.maxReconnectAttempts || 10)) {
      console.error('Max reconnect attempts reached');
      return;
    }

    this.clearReconnectTimer();

    const delay = this.options.reconnectInterval || 3000;
    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts + 1})`);

    this.reconnectTimer = setTimeout(() => {
      this.reconnectAttempts++;
      this.connect();
    }, delay);
  }

  private clearReconnectTimer(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
  }

  private startPing(): void {
    this.stopPing();

    // Send ping every 30 seconds to keep connection alive
    this.pingInterval = setInterval(() => {
      if (this.isConnected()) {
        this.send('ping');
      }
    }, 30000);
  }

  private stopPing(): void {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
    }
  }
}

/**
 * React hook for WebSocket connection
 */
export function useWebSocket(options: Omit<WebSocketClientOptions, 'url' | 'token'> & { enabled?: boolean }) {
  const clientRef = useRef<WebSocketClient | null>(null);
  const { enabled = true, ...clientOptions } = options;

  useEffect(() => {
    if (!enabled) return;

    // Get WebSocket URL and token from environment/config
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8005/ws';
    const token = localStorage.getItem('todo_auth_token'); // Fixed: was 'auth_token'

    if (!token) {
      console.warn('No auth token found, WebSocket not connected');
      return;
    }

    // Create and connect WebSocket client
    clientRef.current = new WebSocketClient({
      url: wsUrl,
      token,
      ...clientOptions,
    });

    clientRef.current.connect();

    // Cleanup on unmount
    return () => {
      if (clientRef.current) {
        clientRef.current.disconnect();
        clientRef.current = null;
      }
    };
  }, [enabled]);

  const send = useCallback((message: string) => {
    clientRef.current?.send(message);
  }, []);

  const isConnected = useCallback(() => {
    return clientRef.current?.isConnected() || false;
  }, []);

  return {
    send,
    isConnected,
    client: clientRef.current,
  };
}
