/**
 * Performance metrics collected from browser
 */
export interface PerformanceMetrics {
  /** Server Response Time (TTFB) in milliseconds */
  serverResponseTime: number;

  /** Total network time in milliseconds */
  networkTime: number;

  /** DOM Content Loaded event time in milliseconds */
  domContentLoaded: number;

  /** Load event time in milliseconds */
  load: number;

  /** Finish time (all resources loaded) in milliseconds */
  finishTime: number;

  /** First Contentful Paint in milliseconds */
  fcp?: number;

  /** Largest Contentful Paint in milliseconds */
  lcp?: number;

  /** Time to Interactive in milliseconds */
  tti?: number;

  /** Total Blocking Time in milliseconds */
  tbt?: number;

  /** Cumulative Layout Shift score */
  cls?: number;

  /** First Input Delay in milliseconds */
  fid?: number;
}

/**
 * Navigation timing data from Performance API
 */
export interface NavigationTiming {
  fetchStart: number;
  requestStart: number;
  responseStart: number;
  responseEnd: number;
  domContentLoadedEventEnd: number;
  loadEventEnd: number;
  domInteractive?: number;
  domComplete?: number;
}

/**
 * Resource timing data (basic)
 */
export interface ResourceTiming {
  name: string;
  fetchStart: number;
  duration: number;
  transferSize: number;
  initiatorType?: string;
  responseStatus?: number;
}

/**
 * Detailed resource timing information
 * Contains comprehensive timing breakdown and size information
 */
export interface DetailedResourceTiming {
  // Basic information
  /** Resource URL */
  url: string;

  /** Resource type (script, css, img, xmlhttprequest, fetch, etc.) */
  type: string;

  /** Protocol (http/1.1, h2, h3, etc.) */
  protocol: string;

  // Timing information (milliseconds, relative to navigation start)
  /** Start time */
  startTime: number;

  /** End time (when response completed) */
  endTime: number;

  /** Total duration */
  duration: number;

  // Timing breakdown
  /** DNS lookup time */
  dnsTime: number;

  /** TCP connection time */
  tcpTime: number;

  /** SSL handshake time */
  sslTime: number;

  /** Wait time (TTFB - Time to First Byte) */
  waitTime: number;

  /** Download time */
  downloadTime: number;

  // Size information (bytes)
  /** Transfer size (including HTTP headers) */
  transferSize: number;

  /** Encoded body size (compressed) */
  encodedSize: number;

  /** Decoded body size (uncompressed) */
  decodedSize: number;

  // Status
  /** Whether loaded from cache */
  cached: boolean;

  /** Compression ratio (encodedSize / decodedSize) */
  compression: number;

  // Metadata
  /** Sample timestamp */
  timestamp: number;

  /** Worker ID that collected this resource */
  workerId: number;
}

/**
 * Resource summary statistics
 */
export interface ResourceSummary {
  /** Total number of resources */
  totalCount: number;

  /** Total transfer size (bytes) */
  totalTransferSize: number;

  /** Total encoded size (bytes) */
  totalEncodedSize: number;

  /** Total decoded size (bytes) */
  totalDecodedSize: number;

  /** Number of cached resources */
  cachedCount: number;

  /** Resources grouped by type */
  byType: Record<string, number>;
}

/**
 * Paint timing data
 */
export interface PaintTiming {
  fcp?: number;
  lcp?: number;
}

/**
 * Web Vitals metrics
 */
export interface WebVitals {
  /** Largest Contentful Paint */
  lcp?: number;

  /** First Input Delay */
  fid?: number;

  /** Cumulative Layout Shift */
  cls?: number;

  /** First Contentful Paint */
  fcp?: number;

  /** Time to First Byte */
  ttfb?: number;

  /** Interaction to Next Paint */
  inp?: number;
}

/**
 * Metric statistics
 */
export interface MetricStats {
  /** Mean value */
  mean: number;

  /** Median value (P50) */
  median: number;

  /** 50th percentile */
  p50: number;

  /** 90th percentile */
  p90: number;

  /** 95th percentile */
  p95: number;

  /** 99th percentile */
  p99: number;

  /** Minimum value */
  min: number;

  /** Maximum value */
  max: number;

  /** Standard deviation */
  std: number;

  /** Sample count */
  count: number;
}

/**
 * All metrics statistics
 */
export interface MetricsStats {
  responseTime: MetricStats;
  serverResponseTime: MetricStats;
  networkTime: MetricStats;
  domContentLoaded: MetricStats;
  load: MetricStats;
  finishTime: MetricStats;
  fcp?: MetricStats;
  lcp?: MetricStats;
  tti?: MetricStats;
}

/**
 * Metric names enum
 */
export enum MetricName {
  RESPONSE_TIME = 'responseTime',
  SERVER_RESPONSE_TIME = 'serverResponseTime',
  NETWORK_TIME = 'networkTime',
  DOM_CONTENT_LOADED = 'domContentLoaded',
  LOAD = 'load',
  FINISH_TIME = 'finishTime',
  FCP = 'fcp',
  LCP = 'lcp',
  TTI = 'tti',
  TBT = 'tbt',
  CLS = 'cls',
  FID = 'fid',
}

/**
 * Metric display configuration
 */
export interface MetricConfig {
  name: MetricName;
  displayName: string;
  unit: string;
  description: string;
  goodThreshold?: number;
  poorThreshold?: number;
}

/**
 * Predefined metric configurations
 */
export const METRIC_CONFIGS: Record<MetricName, MetricConfig> = {
  [MetricName.RESPONSE_TIME]: {
    name: MetricName.RESPONSE_TIME,
    displayName: 'Response Time',
    unit: 'ms',
    description: 'Total time from request start to page load complete',
    goodThreshold: 1000,
    poorThreshold: 3000,
  },
  [MetricName.SERVER_RESPONSE_TIME]: {
    name: MetricName.SERVER_RESPONSE_TIME,
    displayName: 'Server Response Time (TTFB)',
    unit: 'ms',
    description: 'Time to First Byte',
    goodThreshold: 200,
    poorThreshold: 600,
  },
  [MetricName.NETWORK_TIME]: {
    name: MetricName.NETWORK_TIME,
    displayName: 'Network Time',
    unit: 'ms',
    description: 'Total network request time',
    goodThreshold: 500,
    poorThreshold: 1500,
  },
  [MetricName.DOM_CONTENT_LOADED]: {
    name: MetricName.DOM_CONTENT_LOADED,
    displayName: 'DOM Content Loaded',
    unit: 'ms',
    description: 'Time when DOM is fully loaded and parsed',
    goodThreshold: 1500,
    poorThreshold: 3000,
  },
  [MetricName.LOAD]: {
    name: MetricName.LOAD,
    displayName: 'Load',
    unit: 'ms',
    description: 'Time when page and all resources are fully loaded',
    goodThreshold: 2000,
    poorThreshold: 4000,
  },
  [MetricName.FINISH_TIME]: {
    name: MetricName.FINISH_TIME,
    displayName: 'Finish Time',
    unit: 'ms',
    description: 'Time when all network activity is complete',
    goodThreshold: 2500,
    poorThreshold: 5000,
  },
  [MetricName.FCP]: {
    name: MetricName.FCP,
    displayName: 'First Contentful Paint',
    unit: 'ms',
    description: 'Time when first content is painted',
    goodThreshold: 1800,
    poorThreshold: 3000,
  },
  [MetricName.LCP]: {
    name: MetricName.LCP,
    displayName: 'Largest Contentful Paint',
    unit: 'ms',
    description: 'Time when largest content is painted',
    goodThreshold: 2500,
    poorThreshold: 4000,
  },
  [MetricName.TTI]: {
    name: MetricName.TTI,
    displayName: 'Time to Interactive',
    unit: 'ms',
    description: 'Time when page becomes fully interactive',
    goodThreshold: 3800,
    poorThreshold: 7300,
  },
  [MetricName.TBT]: {
    name: MetricName.TBT,
    displayName: 'Total Blocking Time',
    unit: 'ms',
    description: 'Total time blocked by long tasks',
    goodThreshold: 200,
    poorThreshold: 600,
  },
  [MetricName.CLS]: {
    name: MetricName.CLS,
    displayName: 'Cumulative Layout Shift',
    unit: '',
    description: 'Visual stability metric',
    goodThreshold: 0.1,
    poorThreshold: 0.25,
  },
  [MetricName.FID]: {
    name: MetricName.FID,
    displayName: 'First Input Delay',
    unit: 'ms',
    description: 'Time from first user interaction to browser response',
    goodThreshold: 100,
    poorThreshold: 300,
  },
};

