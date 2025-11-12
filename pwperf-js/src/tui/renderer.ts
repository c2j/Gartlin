import blessed from 'blessed';
import contrib from 'blessed-contrib';
import { PerformanceRunner } from '../core/runner';
import { RequestResult } from '../types/result';
import { TestConfig } from '../types/config';
import { calculateStats } from '../stats/calculator';
import { logger } from '../utils/logger';

/**
 * TUI Renderer for real-time performance monitoring
 */
export class TUIRenderer {
  private screen: blessed.Widgets.Screen;
  private grid: any;
  private runner: PerformanceRunner;
  private log = logger.child('TUI');

  // Components
  private headerBox!: blessed.Widgets.BoxElement;
  private statsTable!: any;
  private histogramBar!: any;
  private timeseriesLine!: any;
  private requestsTable!: any;
  private footerBox!: blessed.Widgets.BoxElement;

  // Data
  private results: RequestResult[] = [];
  private timeWindow = 10000; // 10 seconds
  private startTime = 0;
  private config: TestConfig | null = null;
  private isPaused = false;
  private updateInterval: NodeJS.Timeout | null = null;

  constructor(runner: PerformanceRunner) {
    this.runner = runner;
    this.screen = blessed.screen({
      smartCSR: true,
      title: 'Pwperf Performance Test',
      fullUnicode: true,
    });

    this.setupLayout();
    this.setupEventListeners();
  }

  /**
   * Setup the TUI layout
   */
  private setupLayout(): void {
    // Create grid layout
    this.grid = new contrib.grid({
      rows: 12,
      cols: 12,
      screen: this.screen,
    });

    // 1. Header (1 row)
    this.headerBox = this.grid.set(0, 0, 1, 12, blessed.box, {
      content: 'Initializing...',
      tags: true,
      style: {
        fg: 'white',
        bg: 'blue',
        bold: true,
      },
    });

    // 2. Stats Table (3 rows)
    this.statsTable = this.grid.set(1, 0, 3, 12, contrib.table, {
      keys: true,
      fg: 'white',
      selectedFg: 'white',
      selectedBg: 'blue',
      interactive: false,
      label: '📊 Real-time Statistics (Last 10s)',
      width: '100%',
      height: '100%',
      border: { type: 'line', fg: 'cyan' },
      columnSpacing: 2,
      columnWidth: [20, 10, 10, 10, 10, 10, 10],
    });

    // 3. Histogram (4 rows, left half)
    this.histogramBar = this.grid.set(4, 0, 4, 6, contrib.bar, {
      label: '📈 Response Time Distribution (X: Time Range, Y: Request Count)',
      barWidth: 4,
      barSpacing: 6,
      xOffset: 0,
      maxHeight: 9,
      border: { type: 'line', fg: 'cyan' },
      style: {
        bar: 'yellow',
        text: 'green',
      },
    });

    // 4. Time Series (4 rows, right half)
    this.timeseriesLine = this.grid.set(4, 6, 4, 6, contrib.line, {
      label: '📉 Requests per Second (Last 60s)',
      showNthLabel: 5,
      style: {
        line: 'yellow',
        text: 'green',
        baseline: 'black',
      },
      xLabelPadding: 3,
      xPadding: 5,
      border: { type: 'line', fg: 'cyan' },
      wholeNumbersOnly: false,
      legend: { width: 12 },
    });

    // 5. Total Requests Statistics Table (3 rows)
    this.requestsTable = this.grid.set(8, 0, 3, 12, contrib.table, {
      keys: true,
      fg: 'white',
      selectedFg: 'white',
      selectedBg: 'blue',
      interactive: false,
      label: '📊 Total Requests Statistics',
      width: '100%',
      height: '100%',
      border: { type: 'line', fg: 'cyan' },
      columnSpacing: 2,
      columnWidth: [18, 12, 12, 12, 12, 12, 12],
    });

    // 6. Footer (1 row)
    this.footerBox = this.grid.set(11, 0, 1, 12, blessed.box, {
      content: "💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot",
      tags: true,
      style: {
        fg: 'white',
        bg: 'blue',
      },
    });
  }

  /**
   * Setup event listeners
   */
  private setupEventListeners(): void {
    // Listen to Runner events
    this.runner.on('start', (data: { config: TestConfig }) => {
      this.config = data.config;
      this.startTime = Date.now();
      this.log.info('Test started');
    });

    this.runner.on('result', (result: RequestResult) => {
      this.results.push(result);
    });

    this.runner.on('progress', (_data: any) => {
      // Progress updates are handled in render loop
    });

    this.runner.on('complete', () => {
      this.log.success('Test completed');
      this.stop();
    });

    this.runner.on('error', (error: Error) => {
      this.log.error('Test error', error);
    });

    // Keyboard events
    this.screen.key(['q', 'C-c'], () => {
      this.log.info('Quit requested');
      this.runner.stop();
      this.stop();
    });

    this.screen.key(['p'], () => {
      this.isPaused = true;
      this.updateFooter('⏸️  PAUSED - Press "r" to resume');
      this.log.info('Paused');
    });

    this.screen.key(['r'], () => {
      this.isPaused = false;
      this.updateFooter();
      this.log.info('Resumed');
    });

    this.screen.key(['s'], () => {
      this.saveSnapshot();
    });
  }

  /**
   * Start the TUI
   */
  start(): void {
    this.log.info('Starting TUI');
    this.screen.render();

    // Update at ~16 FPS (60ms interval)
    this.updateInterval = setInterval(() => {
      if (!this.isPaused) {
        this.render();
      }
    }, 60);
  }

  /**
   * Stop the TUI
   */
  stop(): void {
    this.log.info('Stopping TUI');

    if (this.updateInterval) {
      clearInterval(this.updateInterval);
      this.updateInterval = null;
    }

    // Destroy screen immediately to return control to caller
    this.screen.destroy();
  }

  /**
   * Render all components
   */
  private render(): void {
    this.updateHeader();
    this.updateStats();
    this.updateHistogram();
    this.updateTimeSeries();
    this.updateTotalStatistics();
    this.screen.render();
  }

  /**
   * Update header with test info
   */
  private updateHeader(): void {
    if (!this.config) return;

    const elapsed = Math.floor((Date.now() - this.startTime) / 1000);
    const remaining = Math.max(0, this.config.duration - elapsed);
    const progress = Math.min(100, (elapsed / this.config.duration) * 100);

    this.headerBox.setContent(
      `{bold}Pwperf Performance Test{/bold} - ${this.config.url}\n` +
        `VUs: ${this.config.vusers} | Duration: ${this.config.duration}s | ` +
        `Elapsed: ${elapsed}s | Remaining: ${remaining}s | Progress: ${progress.toFixed(1)}%`
    );
  }

  /**
   * Update statistics table
   */
  private updateStats(): void {
    // Filter recent results (last 10 seconds)
    const now = Date.now();
    const recentResults = this.results.filter((r) => now - r.timestamp <= this.timeWindow);

    if (recentResults.length === 0) {
      this.statsTable.setData({
        headers: ['Metric', 'P50', 'P90', 'P95', 'Mean', 'Min', 'Max'],
        data: [['No data yet...', '-', '-', '-', '-', '-', '-']],
      });
      return;
    }

    // Calculate stats for each metric
    const metrics = ['responseTime', 'serverResponseTime', 'fcp', 'lcp', 'tti'] as const;
    const metricLabels: Record<string, string> = {
      responseTime: 'Response Time',
      serverResponseTime: 'TTFB',
      fcp: 'FCP',
      lcp: 'LCP',
      tti: 'TTI',
    };

    const data: string[][] = [];

    for (const metric of metrics) {
      const values = recentResults
        .map((r) => r[metric])
        .filter((v): v is number => v !== undefined && v !== null);

      if (values.length > 0) {
        const stats = calculateStats(values);
        data.push([
          metricLabels[metric],
          stats.p50.toFixed(2),
          stats.p90.toFixed(2),
          stats.p95.toFixed(2),
          stats.mean.toFixed(2),
          stats.min.toFixed(2),
          stats.max.toFixed(2),
        ]);
      }
    }

    this.statsTable.setData({
      headers: ['Metric', 'P50', 'P90', 'P95', 'Mean', 'Min', 'Max'],
      data,
    });
  }

  /**
   * Update histogram with response time distribution
   */
  private updateHistogram(): void {
    if (this.results.length === 0) return;

    const responseTimes = this.results.map((r) => r.responseTime);
    const distribution = this.calculateDistribution(responseTimes);

    this.histogramBar.setData({
      titles: distribution.labels,
      data: distribution.values,
    });
  }

  /**
   * Update time series chart
   */
  private updateTimeSeries(): void {
    if (this.results.length === 0) return;

    const timeSeries = this.calculateTimeSeries();

    this.timeseriesLine.setData([
      {
        title: 'req/s',
        x: timeSeries.x,
        y: timeSeries.y,
        style: { line: 'yellow' },
      },
    ]);
  }

  /**
   * Update total requests statistics table
   */
  private updateTotalStatistics(): void {
    if (this.results.length === 0) {
      this.requestsTable.setData({
        headers: ['Metric', 'Total', 'Success', 'Failed', 'Min', 'Max', 'Avg'],
        data: [['No data yet...', '-', '-', '-', '-', '-', '-']],
      });
      return;
    }

    const totalRequests = this.results.length;
    const successRequests = this.results.filter((r) => r.success).length;
    const failedRequests = totalRequests - successRequests;

    // Calculate statistics for different metrics
    const responseTimes = this.results.map((r) => r.responseTime);
    const ttfbs = this.results.filter((r) => r.serverResponseTime).map((r) => r.serverResponseTime!);
    const fcps = this.results.filter((r) => r.fcp).map((r) => r.fcp!);
    const lcps = this.results.filter((r) => r.lcp).map((r) => r.lcp!);
    const finishTimes = this.results.filter((r) => r.finishTime).map((r) => r.finishTime!);

    const calcStats = (values: number[]) => {
      if (values.length === 0) return { min: 'N/A', max: 'N/A', avg: 'N/A' };
      const min = Math.min(...values).toFixed(1);
      const max = Math.max(...values).toFixed(1);
      const avg = (values.reduce((a, b) => a + b, 0) / values.length).toFixed(1);
      return { min: `${min}ms`, max: `${max}ms`, avg: `${avg}ms` };
    };

    const responseStats = calcStats(responseTimes);
    const ttfbStats = calcStats(ttfbs);
    const fcpStats = calcStats(fcps);
    const lcpStats = calcStats(lcps);
    const finishStats = calcStats(finishTimes);

    const data = [
      [
        'Total Requests',
        totalRequests.toString(),
        successRequests.toString(),
        failedRequests.toString(),
        '-',
        '-',
        '-',
      ],
      [
        'Response Time',
        `${totalRequests}`,
        '-',
        '-',
        responseStats.min,
        responseStats.max,
        responseStats.avg,
      ],
      ['TTFB', `${ttfbs.length}`, '-', '-', ttfbStats.min, ttfbStats.max, ttfbStats.avg],
      ['FCP', `${fcps.length}`, '-', '-', fcpStats.min, fcpStats.max, fcpStats.avg],
      ['LCP', `${lcps.length}`, '-', '-', lcpStats.min, lcpStats.max, lcpStats.avg],
      [
        'Finish Time',
        `${finishTimes.length}`,
        '-',
        '-',
        finishStats.min,
        finishStats.max,
        finishStats.avg,
      ],
    ];

    this.requestsTable.setData({
      headers: ['Metric', 'Total', 'Success', 'Failed', 'Min', 'Max', 'Avg'],
      data,
    });
  }

  /**
   * Update footer message
   */
  private updateFooter(message?: string): void {
    const defaultMessage =
      "💡 Press 'q' to quit | 'p' to pause | 'r' to resume | 's' to save snapshot";
    this.footerBox.setContent(message || defaultMessage);
  }

  /**
   * Calculate distribution of values into buckets
   */
  private calculateDistribution(values: number[]): { labels: string[]; values: number[] } {
    if (values.length === 0) {
      return { labels: [], values: [] };
    }

    const min = Math.min(...values);
    const max = Math.max(...values);
    const range = max - min;

    // Create 8 buckets
    const bucketCount = 8;
    const bucketSize = range / bucketCount;
    const buckets: number[] = new Array(bucketCount).fill(0);
    const labels: string[] = [];

    // Create labels
    for (let i = 0; i < bucketCount; i++) {
      const start = min + i * bucketSize;
      const end = min + (i + 1) * bucketSize;
      labels.push(`${start.toFixed(0)}-${end.toFixed(0)}ms`);
    }

    // Fill buckets
    for (const value of values) {
      const bucketIndex = Math.min(Math.floor((value - min) / bucketSize), bucketCount - 1);
      buckets[bucketIndex]++;
    }

    return { labels, values: buckets };
  }

  /**
   * Calculate time series data (requests per second)
   */
  private calculateTimeSeries(): { x: string[]; y: number[] } {
    if (this.results.length === 0) {
      return { x: ['0s'], y: [0] };
    }

    const now = Date.now();
    const windowSize = 60000; // 60 seconds
    const bucketSize = 1000; // 1 second buckets
    const bucketCount = windowSize / bucketSize;

    const buckets: number[] = new Array(bucketCount).fill(0);
    const labels: string[] = [];

    // Create labels
    for (let i = 0; i < bucketCount; i++) {
      labels.push(`${i}s`);
    }

    // Fill buckets
    for (const result of this.results) {
      const age = now - result.timestamp;
      if (age <= windowSize) {
        const bucketIndex = Math.floor(age / bucketSize);
        if (bucketIndex >= 0 && bucketIndex < bucketCount) {
          buckets[bucketCount - 1 - bucketIndex]++;
        }
      }
    }

    return { x: labels, y: buckets };
  }

  /**
   * Save snapshot of current results
   */
  private saveSnapshot(): void {
    try {
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
      const filename = `pwperf-snapshot-${timestamp}.json`;

      const snapshot = {
        timestamp: new Date().toISOString(),
        config: this.config,
        results: this.results,
        summary: {
          totalSamples: this.results.length,
          successRate:
            this.results.filter((r) => r.success).length / this.results.length,
          duration: Date.now() - this.startTime,
        },
      };

      const fs = require('fs');
      fs.writeFileSync(filename, JSON.stringify(snapshot, null, 2));

      this.updateFooter(`✅ Snapshot saved to ${filename}`);
      this.log.success(`Snapshot saved to ${filename}`);

      // Reset footer after 3 seconds
      setTimeout(() => {
        this.updateFooter();
      }, 3000);
    } catch (error) {
      this.log.error('Failed to save snapshot', error);
      this.updateFooter('❌ Failed to save snapshot');
      setTimeout(() => {
        this.updateFooter();
      }, 3000);
    }
  }

  /**
   * Get current test status
   */
  getStatus(): {
    totalSamples: number;
    successRate: number;
    elapsedTime: number;
    isPaused: boolean;
  } {
    return {
      totalSamples: this.results.length,
      successRate:
        this.results.length > 0
          ? this.results.filter((r) => r.success).length / this.results.length
          : 0,
      elapsedTime: Date.now() - this.startTime,
      isPaused: this.isPaused,
    };
  }
}

