import { TestConfig } from './config';
import { MetricsStats, DetailedResourceTiming, ResourceSummary } from './metrics';

/**
 * Single request result
 */
export interface RequestResult {
  /** Timestamp when request started */
  timestamp: number;

  /** Worker ID that performed the request */
  workerId: number;

  /** Whether request was successful */
  success: boolean;

  /** HTTP status code */
  statusCode?: number;

  /** Total response time in milliseconds */
  responseTime: number;

  /** Server response time (TTFB) in milliseconds */
  serverResponseTime?: number;

  /** Network time in milliseconds */
  networkTime?: number;

  /** DOM Content Loaded time in milliseconds */
  domContentLoaded?: number;

  /** Load event time in milliseconds */
  load?: number;

  /** Finish time in milliseconds */
  finishTime?: number;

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

  /** Error message if request failed */
  error?: string;

  /** Error stack trace */
  errorStack?: string;

  /** Detailed resource timing data (optional, only collected if enabled) */
  resources?: DetailedResourceTiming[];

  /** Resource summary statistics (optional, only collected if enabled) */
  resourceSummary?: ResourceSummary;
}

/**
 * Test summary statistics
 */
export interface TestSummary {
  /** Total number of samples collected */
  totalSamples: number;

  /** Number of valid samples */
  validSamples: number;

  /** Number of failed samples */
  failedSamples: number;

  /** Success rate (0-1) */
  successRate: number;

  /** Total test duration in milliseconds */
  duration: number;

  /** Requests per second */
  rps: number;

  /** Average response time */
  avgResponseTime: number;

  /** Median response time */
  medianResponseTime: number;

  /** 95th percentile response time */
  p95ResponseTime: number;

  /** 99th percentile response time */
  p99ResponseTime: number;
}

/**
 * Complete test result
 */
export interface TestResult {
  /** Test configuration */
  config: TestConfig;

  /** Test start timestamp */
  startTime: number;

  /** Test end timestamp */
  endTime: number;

  /** Total test duration in milliseconds */
  duration: number;

  /** All collected samples */
  samples: RequestResult[];

  /** Test summary */
  summary: TestSummary;

  /** Metrics statistics */
  metrics: MetricsStats;

  /** Threshold violations */
  violations?: ThresholdViolation[];

  /** Lighthouse results (if enabled) */
  lighthouse?: LighthouseResult;
}

/**
 * Threshold violation
 */
export interface ThresholdViolation {
  /** Metric name */
  metric: string;

  /** Actual value */
  actualValue: number;

  /** Threshold value */
  thresholdValue: number;

  /** Violation type */
  type: 'max' | 'min';

  /** Severity level */
  severity: 'warning' | 'error';

  /** Description */
  description: string;
}

/**
 * Lighthouse result
 */
export interface LighthouseResult {
  /** Overall performance score (0-100) */
  performanceScore: number;

  /** Accessibility score (0-100) */
  accessibilityScore: number;

  /** Best practices score (0-100) */
  bestPracticesScore: number;

  /** SEO score (0-100) */
  seoScore: number;

  /** Core Web Vitals */
  webVitals: {
    lcp?: number;
    fid?: number;
    cls?: number;
  };

  /** Detailed metrics */
  metrics: {
    firstContentfulPaint?: number;
    largestContentfulPaint?: number;
    timeToInteractive?: number;
    totalBlockingTime?: number;
    cumulativeLayoutShift?: number;
    speedIndex?: number;
  };

  /** Opportunities for improvement */
  opportunities?: Array<{
    title: string;
    description: string;
    savings: number;
  }>;

  /** Diagnostics */
  diagnostics?: Array<{
    title: string;
    description: string;
  }>;
}

/**
 * Worker status
 */
export interface WorkerStatus {
  /** Worker ID */
  id: number;

  /** Current state */
  state: 'idle' | 'running' | 'error' | 'stopped';

  /** Number of requests completed */
  requestsCompleted: number;

  /** Number of requests failed */
  requestsFailed: number;

  /** Last error message */
  lastError?: string;

  /** Last request timestamp */
  lastRequestTime?: number;
}

/**
 * Real-time test status
 */
export interface TestStatus {
  /** Test state */
  state: 'initializing' | 'running' | 'stopping' | 'completed' | 'failed';

  /** Elapsed time in milliseconds */
  elapsedTime: number;

  /** Remaining time in milliseconds */
  remainingTime: number;

  /** Progress percentage (0-100) */
  progress: number;

  /** Current RPS */
  currentRPS: number;

  /** Total samples collected */
  totalSamples: number;

  /** Failed samples */
  failedSamples: number;

  /** Success rate */
  successRate: number;

  /** Worker statuses */
  workers: WorkerStatus[];

  /** Recent samples (last 10) */
  recentSamples: RequestResult[];

  /** Current metrics snapshot */
  currentMetrics?: Partial<MetricsStats>;
}

/**
 * Export format options
 */
export type ExportFormat = 'html' | 'json' | 'pdf' | 'csv';

/**
 * Report generation options
 */
export interface ReportOptions {
  /** Output file path */
  outputPath: string;

  /** Report format */
  format: ExportFormat;

  /** Include raw samples */
  includeRawData?: boolean;

  /** Include charts */
  includeCharts?: boolean;

  /** Custom title */
  title?: string;

  /** Custom description */
  description?: string;

  /** Template path (for custom templates) */
  templatePath?: string;
}

