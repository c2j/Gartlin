/**
 * Test configuration interface
 */
export interface TestConfig {
  /** Target URL to test */
  url: string;

  /** Number of virtual users (concurrent browsers) */
  vusers: number;

  /** Test duration in seconds */
  duration: number;

  /** Sampling interval in seconds */
  samplingInterval: number;

  /** Request timeout in seconds */
  timeout: number;

  /** Run browser in headless mode */
  headless: boolean;

  /** Output file path */
  outputFile?: string;

  /** Output format */
  outputFormat: 'html' | 'json' | 'pdf';

  /** Enable TUI (Terminal UI) */
  useTUI: boolean;

  /** Browser type */
  browser?: 'chromium' | 'firefox' | 'webkit';

  /** Device emulation */
  device?: string;

  /** Viewport size */
  viewport?: {
    width: number;
    height: number;
  };

  /** User agent */
  userAgent?: string;

  /** Extra HTTP headers */
  headers?: Record<string, string>;

  /** Cookies to inject */
  cookies?: Array<{
    name: string;
    value: string;
    domain?: string;
    path?: string;
  }>;

  /** Authentication config */
  auth?: {
    type: 'cookie' | 'header' | 'basic';
    credentials?: Record<string, string>;
  };

  /** Custom script path */
  scriptPath?: string;

  /** Network interception rules */
  networkRules?: NetworkRule[];

  /** Enable Lighthouse integration */
  lighthouse?: boolean;

  /** Performance thresholds */
  thresholds?: PerformanceThresholds;

  /** Collect detailed resource timing data */
  collectResourceDetails?: boolean;

  /** Resource collection sampling rate (1 = every sample, 5 = every 5th sample) */
  resourceSamplingRate?: number;

  /** Filter resources by type (if not specified, collect all) */
  resourceTypeFilter?: string[];
}

/**
 * Network interception rule
 */
export interface NetworkRule {
  /** URL pattern to match */
  pattern: string | RegExp;

  /** Action to take */
  action: 'block' | 'delay' | 'mock';

  /** Delay in milliseconds (for 'delay' action) */
  delay?: number;

  /** Mock response (for 'mock' action) */
  mockResponse?: {
    status: number;
    headers?: Record<string, string>;
    body?: string;
  };
}

/**
 * Performance thresholds for validation
 */
export interface PerformanceThresholds {
  /** Maximum acceptable response time (ms) */
  maxResponseTime?: number;

  /** Maximum acceptable server response time (ms) */
  maxServerResponseTime?: number;

  /** Maximum acceptable FCP (ms) */
  maxFCP?: number;

  /** Maximum acceptable LCP (ms) */
  maxLCP?: number;

  /** Minimum acceptable success rate (0-1) */
  minSuccessRate?: number;

  /** Maximum acceptable P95 response time (ms) */
  maxP95?: number;

  /** Maximum acceptable P99 response time (ms) */
  maxP99?: number;
}

/**
 * Default configuration values
 */
export const DEFAULT_CONFIG: Partial<TestConfig> = {
  vusers: 1,
  duration: 60,
  samplingInterval: 2,
  timeout: 30,
  headless: true,
  outputFormat: 'html',
  useTUI: true,
  browser: 'chromium',
  collectResourceDetails: false,
  resourceSamplingRate: 1,
};

