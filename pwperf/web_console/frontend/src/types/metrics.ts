/*TypeScript 类型定义 - 性能指标相关*/

export interface ConcurrentMetrics {
  currentVU: number;
  activeConnections: number;
  maxVU: number;
  trend: 'up' | 'down' | 'stable';
}

export interface ResponseTimeMetrics {
  p50: number;
  p90: number;
  p95: number;
  p99: number;
  avg: number;
  min: number;
  max: number;
  trend: 'up' | 'down' | 'stable';
}

export interface TPSMetrics {
  current: number;
  avg: number;
  peak: number;
  trend: 'up' | 'down' | 'stable';
}

export interface RealtimeData {
  testId: string;
  timestamp: number;
  elapsed: number;
  total: number;
  concurrentMetrics: ConcurrentMetrics;
  responseTimeMetrics: ResponseTimeMetrics;
  tpsMetrics: TPSMetrics;
}

export interface TestConfig {
  name?: string;
  url: string;
  vusers: number;
  duration: number;
  sampling_interval: number;
  headless: boolean;
}

export interface TestRecord {
  id: string;
  name?: string;
  url: string;
  vusers: number;
  duration: number;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'stopped';
  start_time: string;
  end_time?: string;
  summary?: any;
}

export type Trend = 'up' | 'down' | 'stable';
