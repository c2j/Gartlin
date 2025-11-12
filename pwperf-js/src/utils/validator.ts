import { TestConfig } from '../types/config';

/**
 * Validation error
 */
export class ValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'ValidationError';
  }
}

/**
 * Validate test configuration
 */
export function validateConfig(config: TestConfig): void {
  const errors: string[] = [];

  // Validate URL
  if (!config.url) {
    errors.push('URL is required');
  } else {
    try {
      new URL(config.url);
    } catch {
      errors.push('Invalid URL format');
    }
  }

  // Validate vusers
  if (!Number.isInteger(config.vusers) || config.vusers < 1) {
    errors.push('Virtual users must be a positive integer');
  }
  if (config.vusers > 100) {
    errors.push('Virtual users cannot exceed 100 (resource limitation)');
  }

  // Validate duration
  if (!Number.isInteger(config.duration) || config.duration < 1) {
    errors.push('Duration must be a positive integer (seconds)');
  }
  if (config.duration > 3600) {
    errors.push('Duration cannot exceed 3600 seconds (1 hour)');
  }

  // Validate sampling interval
  if (!Number.isInteger(config.samplingInterval) || config.samplingInterval < 1) {
    errors.push('Sampling interval must be a positive integer (seconds)');
  }
  if (config.samplingInterval > config.duration) {
    errors.push('Sampling interval cannot exceed test duration');
  }

  // Validate timeout
  if (!Number.isInteger(config.timeout) || config.timeout < 1) {
    errors.push('Timeout must be a positive integer (seconds)');
  }
  if (config.timeout > 300) {
    errors.push('Timeout cannot exceed 300 seconds (5 minutes)');
  }

  // Validate output format
  const validFormats = ['html', 'json', 'pdf'];
  if (!validFormats.includes(config.outputFormat)) {
    errors.push(`Output format must be one of: ${validFormats.join(', ')}`);
  }

  // Validate browser
  if (config.browser) {
    const validBrowsers = ['chromium', 'firefox', 'webkit'];
    if (!validBrowsers.includes(config.browser)) {
      errors.push(`Browser must be one of: ${validBrowsers.join(', ')}`);
    }
  }

  // Validate viewport
  if (config.viewport) {
    if (!Number.isInteger(config.viewport.width) || config.viewport.width < 1) {
      errors.push('Viewport width must be a positive integer');
    }
    if (!Number.isInteger(config.viewport.height) || config.viewport.height < 1) {
      errors.push('Viewport height must be a positive integer');
    }
  }

  // Validate thresholds
  if (config.thresholds) {
    const { thresholds } = config;

    if (thresholds.maxResponseTime !== undefined && thresholds.maxResponseTime < 0) {
      errors.push('Max response time threshold must be non-negative');
    }

    if (thresholds.maxServerResponseTime !== undefined && thresholds.maxServerResponseTime < 0) {
      errors.push('Max server response time threshold must be non-negative');
    }

    if (thresholds.maxFCP !== undefined && thresholds.maxFCP < 0) {
      errors.push('Max FCP threshold must be non-negative');
    }

    if (thresholds.maxLCP !== undefined && thresholds.maxLCP < 0) {
      errors.push('Max LCP threshold must be non-negative');
    }

    if (
      thresholds.minSuccessRate !== undefined &&
      (thresholds.minSuccessRate < 0 || thresholds.minSuccessRate > 1)
    ) {
      errors.push('Min success rate threshold must be between 0 and 1');
    }

    if (thresholds.maxP95 !== undefined && thresholds.maxP95 < 0) {
      errors.push('Max P95 threshold must be non-negative');
    }

    if (thresholds.maxP99 !== undefined && thresholds.maxP99 < 0) {
      errors.push('Max P99 threshold must be non-negative');
    }
  }

  // Throw error if validation failed
  if (errors.length > 0) {
    throw new ValidationError(`Configuration validation failed:\n  - ${errors.join('\n  - ')}`);
  }
}

/**
 * Validate URL format
 */
export function validateURL(url: string): boolean {
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
}

/**
 * Validate positive integer
 */
export function validatePositiveInteger(value: number, name: string): void {
  if (!Number.isInteger(value) || value < 1) {
    throw new ValidationError(`${name} must be a positive integer`);
  }
}

/**
 * Validate range
 */
export function validateRange(
  value: number,
  min: number,
  max: number,
  name: string,
): void {
  if (value < min || value > max) {
    throw new ValidationError(`${name} must be between ${min} and ${max}`);
  }
}

/**
 * Validate file path
 */
export function validateFilePath(path: string): boolean {
  // Basic validation - check for invalid characters
  const invalidChars = /[<>:"|?*]/;
  return !invalidChars.test(path);
}

/**
 * Sanitize file name
 */
export function sanitizeFileName(fileName: string): string {
  // Remove invalid characters
  return fileName.replace(/[<>:"|?*]/g, '_').replace(/\s+/g, '_');
}

