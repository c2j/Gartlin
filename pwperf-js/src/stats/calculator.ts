import * as stats from 'simple-statistics';
import { MetricStats } from '../types/metrics';

/**
 * Calculate statistics for a dataset
 */
export function calculateStats(values: number[]): MetricStats {
  if (values.length === 0) {
    return {
      mean: 0,
      median: 0,
      p50: 0,
      p90: 0,
      p95: 0,
      p99: 0,
      min: 0,
      max: 0,
      std: 0,
      count: 0,
    };
  }

  // Sort values for percentile calculation
  const sorted = [...values].sort((a, b) => a - b);

  return {
    mean: stats.mean(values),
    median: stats.median(sorted),
    p50: stats.quantile(sorted, 0.5),
    p90: stats.quantile(sorted, 0.9),
    p95: stats.quantile(sorted, 0.95),
    p99: stats.quantile(sorted, 0.99),
    min: stats.min(values),
    max: stats.max(values),
    std: values.length > 1 ? stats.standardDeviation(values) : 0,
    count: values.length,
  };
}

/**
 * Calculate percentile
 */
export function calculatePercentile(values: number[], percentile: number): number {
  if (values.length === 0) {
    return 0;
  }

  const sorted = [...values].sort((a, b) => a - b);
  return stats.quantile(sorted, percentile);
}

/**
 * Calculate multiple percentiles
 */
export function calculatePercentiles(
  values: number[],
  percentiles: number[],
): Record<string, number> {
  if (values.length === 0) {
    return percentiles.reduce((acc, p) => {
      acc[`p${p * 100}`] = 0;
      return acc;
    }, {} as Record<string, number>);
  }

  const sorted = [...values].sort((a, b) => a - b);
  return percentiles.reduce((acc, p) => {
    acc[`p${p * 100}`] = stats.quantile(sorted, p);
    return acc;
  }, {} as Record<string, number>);
}

/**
 * Calculate mean
 */
export function calculateMean(values: number[]): number {
  if (values.length === 0) {
    return 0;
  }
  return stats.mean(values);
}

/**
 * Calculate median
 */
export function calculateMedian(values: number[]): number {
  if (values.length === 0) {
    return 0;
  }
  const sorted = [...values].sort((a, b) => a - b);
  return stats.median(sorted);
}

/**
 * Calculate standard deviation
 */
export function calculateStandardDeviation(values: number[]): number {
  if (values.length <= 1) {
    return 0;
  }
  return stats.standardDeviation(values);
}

/**
 * Calculate variance
 */
export function calculateVariance(values: number[]): number {
  if (values.length <= 1) {
    return 0;
  }
  return stats.variance(values);
}

/**
 * Calculate min
 */
export function calculateMin(values: number[]): number {
  if (values.length === 0) {
    return 0;
  }
  return stats.min(values);
}

/**
 * Calculate max
 */
export function calculateMax(values: number[]): number {
  if (values.length === 0) {
    return 0;
  }
  return stats.max(values);
}

/**
 * Calculate sum
 */
export function calculateSum(values: number[]): number {
  if (values.length === 0) {
    return 0;
  }
  return stats.sum(values);
}

/**
 * Calculate coefficient of variation (CV)
 */
export function calculateCoefficientOfVariation(values: number[]): number {
  if (values.length <= 1) {
    return 0;
  }
  const mean = stats.mean(values);
  if (mean === 0) {
    return 0;
  }
  const std = stats.standardDeviation(values);
  return std / mean;
}

/**
 * Calculate histogram bins
 */
export function calculateHistogram(
  values: number[],
  binCount = 10,
): Array<{ min: number; max: number; count: number }> {
  if (values.length === 0) {
    return [];
  }

  const min = stats.min(values);
  const max = stats.max(values);
  const binSize = (max - min) / binCount;

  const bins: Array<{ min: number; max: number; count: number }> = [];

  for (let i = 0; i < binCount; i++) {
    const binMin = min + i * binSize;
    const binMax = i === binCount - 1 ? max : binMin + binSize;
    bins.push({ min: binMin, max: binMax, count: 0 });
  }

  for (const value of values) {
    const binIndex = Math.min(Math.floor((value - min) / binSize), binCount - 1);
    bins[binIndex].count++;
  }

  return bins;
}

/**
 * Calculate moving average
 */
export function calculateMovingAverage(values: number[], windowSize: number): number[] {
  if (values.length === 0 || windowSize <= 0) {
    return [];
  }

  const result: number[] = [];
  for (let i = 0; i < values.length; i++) {
    const start = Math.max(0, i - windowSize + 1);
    const window = values.slice(start, i + 1);
    result.push(stats.mean(window));
  }

  return result;
}

/**
 * Calculate rate (requests per second)
 */
export function calculateRate(count: number, durationMs: number): number {
  if (durationMs === 0) {
    return 0;
  }
  return (count / durationMs) * 1000;
}

/**
 * Calculate throughput (bytes per second)
 */
export function calculateThroughput(bytes: number, durationMs: number): number {
  if (durationMs === 0) {
    return 0;
  }
  return (bytes / durationMs) * 1000;
}

/**
 * Calculate error rate
 */
export function calculateErrorRate(errors: number, total: number): number {
  if (total === 0) {
    return 0;
  }
  return errors / total;
}

/**
 * Calculate success rate
 */
export function calculateSuccessRate(successes: number, total: number): number {
  if (total === 0) {
    return 0;
  }
  return successes / total;
}

/**
 * Detect outliers using IQR method
 */
export function detectOutliers(values: number[]): {
  outliers: number[];
  lowerBound: number;
  upperBound: number;
} {
  if (values.length < 4) {
    return { outliers: [], lowerBound: 0, upperBound: 0 };
  }

  const sorted = [...values].sort((a, b) => a - b);
  const q1 = stats.quantile(sorted, 0.25);
  const q3 = stats.quantile(sorted, 0.75);
  const iqr = q3 - q1;

  const lowerBound = q1 - 1.5 * iqr;
  const upperBound = q3 + 1.5 * iqr;

  const outliers = values.filter((v) => v < lowerBound || v > upperBound);

  return { outliers, lowerBound, upperBound };
}

/**
 * Calculate correlation coefficient between two datasets
 */
export function calculateCorrelation(x: number[], y: number[]): number {
  if (x.length !== y.length || x.length < 2) {
    return 0;
  }

  return stats.sampleCorrelation(x, y);
}

/**
 * Calculate linear regression
 */
export function calculateLinearRegression(
  x: number[],
  y: number[],
): { slope: number; intercept: number; r2: number } {
  if (x.length !== y.length || x.length < 2) {
    return { slope: 0, intercept: 0, r2: 0 };
  }

  const pairs = x.map((xi, i) => [xi, y[i]]);
  const regression = stats.linearRegression(pairs as [number, number][]);
  const r = stats.sampleCorrelation(x, y);

  return {
    slope: regression.m,
    intercept: regression.b,
    r2: r * r,
  };
}

