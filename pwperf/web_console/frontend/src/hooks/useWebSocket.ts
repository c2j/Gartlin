/* WebSocket 自定义 Hook - 兼容 React 严格模式 */

import { useEffect, useRef, useState, useCallback } from 'react';
import type { RealtimeData } from '../types/metrics';

/**
 * 数据适配器 - 将后端扁平数据结构转换为前端嵌套结构
 */
function adaptBackendData(backendData: any, testId: string): RealtimeData {
  return {
    testId,
    timestamp: Date.now(),
    elapsed: backendData.elapsed || 0,
    total: backendData.total_requests || 0,
    concurrentMetrics: {
      currentVU: backendData.current_vusers || 0,
      activeConnections: backendData.current_vusers || 0,
      maxVU: backendData.current_vusers || 0,
      trend: 'stable' as const
    },
    responseTimeMetrics: {
      p50: backendData.p50_response_time || 0,
      p90: backendData.p90_response_time || 0,
      p95: backendData.p95_response_time || 0,
      p99: backendData.p99_response_time || 0,
      avg: backendData.avg_response_time || 0,
      min: backendData.min_response_time || 0,
      max: backendData.max_response_time || 0,
      trend: 'stable' as const
    },
    tpsMetrics: {
      current: backendData.tps || 0,
      avg: backendData.tps || 0,
      peak: backendData.tps || 0,
      trend: 'stable' as const
    }
  };
}

interface UseWebSocketOptions {
  onMessage?: (data: RealtimeData) => void;
  onOpen?: () => void;
  onClose?: () => void;
  onError?: (error: any) => void;
}

/**
 * 单例 WebSocket 管理器
 * 确保整个应用中只有一个 WebSocket 实例
 */
class WebSocketManager {
  private static instance: WebSocketManager;
  private ws: WebSocket | null = null;
  private url: string = '';
  private options: UseWebSocketOptions = {};
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectTimer: NodeJS.Timeout | null = null;
  private heartbeatTimer: NodeJS.Timeout | null = null;
  private listeners: Set<() => void> = new Set();
  private connectionState: 'connecting' | 'open' | 'closed' = 'closed';
  private error: string | null = null;

  static getInstance(): WebSocketManager {
    if (!WebSocketManager.instance) {
      WebSocketManager.instance = new WebSocketManager();
    }
    return WebSocketManager.instance;
  }

  connect(url: string, options: UseWebSocketOptions) {
    // 如果已经连接到相同的 URL 且连接正常，不重复连接
    if (this.ws && this.url === url && this.ws.readyState === WebSocket.OPEN) {
      console.log('WebSocket 已连接，跳过重复连接');
      return;
    }

    // 如果正在连接，等待
    if (this.ws && this.ws.readyState === WebSocket.CONNECTING) {
      console.log('WebSocket 正在连接中，等待完成...');
      return;
    }

    this.url = url;
    this.options = options;
    this.reconnectAttempts = 0;
    this.connectionState = 'connecting';
    this.notifyListeners();

    // 清理旧连接
    this.cleanup();

    console.log('建立 WebSocket 连接:', url);
    try {
      this.ws = new WebSocket(url);

      this.ws.onopen = () => {
        console.log('WebSocket 连接已建立');
        this.connectionState = 'open';
        this.error = null;
        this.reconnectAttempts = 0;
        this.options.onOpen?.();

        // 启动心跳
        this.startHeartbeat();
        this.notifyListeners();
      };

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'test_progress') {
            // 使用数据适配器转换格式
            const adaptedData = adaptBackendData(data.data, this.url.split('/').pop() || 'unknown');
            this.options.onMessage?.(adaptedData);
          } else if (data.type === 'pong') {
            console.log('收到心跳响应');
          }
        } catch (err) {
          console.error('Failed to parse WebSocket message:', err);
        }
      };

      this.ws.onclose = (event) => {
        console.log('WebSocket 连接已关闭:', event.code, event.reason);
        this.connectionState = 'closed';
        this.stopHeartbeat();
        this.options.onClose?.();

        // 尝试重连（如果不是正常关闭）
        if (event.code !== 1000 && this.reconnectAttempts < this.maxReconnectAttempts) {
          this.reconnectAttempts++;
          const delay = Math.pow(2, this.reconnectAttempts) * 1000;
          console.log(`尝试重连 (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
          this.reconnectTimer = setTimeout(() => {
            this.connect(this.url, this.options);
          }, delay);
        } else if (this.reconnectAttempts >= this.maxReconnectAttempts) {
          this.error = 'Maximum reconnection attempts reached';
        }

        this.notifyListeners();
      };

      this.ws.onerror = (err) => {
        console.error('WebSocket 错误:', err);
        this.error = 'WebSocket connection error';
        this.options.onError?.(err);
        this.notifyListeners();
      };
    } catch (err) {
      console.error('创建 WebSocket 连接失败:', err);
      this.error = 'Failed to create WebSocket connection';
      this.options.onError?.(err);
      this.connectionState = 'closed';
      this.notifyListeners();
    }
  }

  disconnect() {
    console.log('手动断开 WebSocket 连接');
    this.stopHeartbeat();
    this.cleanup();
    this.connectionState = 'closed';
    this.notifyListeners();
  }

  sendMessage(message: any): Promise<boolean> {
    return new Promise((resolve) => {
      // 等待连接建立（最多 2 秒）
      let attempts = 0;
      const maxAttempts = 20;

      const checkAndSend = () => {
        attempts++;

        if (this.ws?.readyState === WebSocket.OPEN) {
          this.ws.send(JSON.stringify(message));
          resolve(true);
        } else if (attempts < maxAttempts) {
          // 每 100ms 检查一次
          setTimeout(checkAndSend, 100);
        } else {
          console.warn('WebSocket 连接超时，发送失败');
          resolve(false);
        }
      };

      checkAndSend();
    });
  }

  getConnectionState() {
    return this.connectionState;
  }

  getError() {
    return this.error;
  }

  subscribe(callback: () => void) {
    this.listeners.add(callback);
    return () => this.listeners.delete(callback);
  }

  private notifyListeners() {
    this.listeners.forEach(callback => callback());
  }

  private startHeartbeat() {
    this.stopHeartbeat();
    this.heartbeatTimer = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.sendMessage({
          type: 'ping',
          timestamp: Date.now()
        });
      }
    }, 30000);
  }

  private stopHeartbeat() {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
  }

  private cleanup() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}

export function useWebSocket(url: string, options: UseWebSocketOptions = {}) {
  const [, setForceUpdate] = useState(0);
  const wsManager = WebSocketManager.getInstance();

  useEffect(() => {
    // 订阅连接状态变化
    const unsubscribe = wsManager.subscribe(() => {
      setForceUpdate(prev => prev + 1);
    });

    // 建立连接
    wsManager.connect(url, options);

    return () => {
      unsubscribe();
      // 注意：这里不主动断开连接，让单例管理器维护连接
    };
  }, [url]);

  const disconnect = useCallback(() => {
    wsManager.disconnect();
  }, []);

  const sendMessage = useCallback((message: any) => {
    return wsManager.sendMessage(message);
  }, []);

  return {
    status: wsManager.getConnectionState(),
    error: wsManager.getError(),
    sendMessage,
    disconnect,
    reconnect: () => {
      wsManager.disconnect();
      setTimeout(() => {
        wsManager.connect(url, options);
      }, 100);
    }
  };
}
