import { chromium, firefox, webkit, Browser, BrowserContext } from 'playwright';
import { EventEmitter } from 'events';
import { TestConfig } from '../types/config';
import { TestResult, RequestResult, TestSummary } from '../types/result';
import { MetricsStats } from '../types/metrics';
import { VUWorker } from './worker';
import { calculateStats } from '../stats/calculator';
import { logger } from '../utils/logger';
import { sleep } from '../utils/helpers';
import path from 'path';
// const os = require('os');

/**
 * Performance test runner
 * Manages virtual users and collects results
 */
export class PerformanceRunner extends EventEmitter {
  private config: TestConfig;
  private workers: VUWorker[] = [];
  private results: RequestResult[] = [];
  private browser: Browser | null = null;
  private contexts: BrowserContext[] = [];
  private startTime = 0;
  private endTime = 0;
  private stopRequested = false;
  private log = logger.child('Runner');

  constructor(config: TestConfig) {
    super();
    this.config = config;
  }

  /**
   * Run the performance test
   */
  async run(): Promise<TestResult> {
    this.log.info('Starting performance test');
    this.emit('start', { config: this.config });
    this.startTime = Date.now();

    try {
      // Launch browser
      await this.launchBrowser();

      // Create and start workers
      await this.createWorkers();

      // Wait for test duration or manual stop
      await this.waitForCompletion();

      // Stop all workers
      await this.stopAllWorkers();

      // Close browser
      await this.closeBrowser();

      // Build and return result
      this.endTime = Date.now();
      const result = this.buildResult();

      this.log.success('Performance test completed');
      this.emit('complete', result);

      return result;
    } catch (error) {
      this.log.error('Performance test failed', error);
      this.emit('error', error);
      throw error;
    }
  }

  

  /**
   * Launch browser
   */
  private async launchBrowser(): Promise<void> {
    this.log.info(`Launching ${this.config.browser || 'chromium'} browser`);

    const browserType = this.config.browser || 'chromium';
    var executablePath = undefined;
    if (process.platform === 'linux' && browserType == 'chromium' ) {
      // 快照根目录 = path.dirname(process.argv0)
      const snapRoot = path.dirname(process.argv0);
      // 注意通配符：打包后目录名固定，可用 * 匹配版本号
      executablePath =  path.join(
        snapRoot,
        '.local-browsers/chromium-1194/chrome-linux/chrome'
      );
    }
    const launchOptions = {
      headless: this.config.headless,
      executablePath: executablePath,
    };

    switch (browserType) {
      case 'firefox':
        this.browser = await firefox.launch(launchOptions);
        break;
      case 'webkit':
        this.browser = await webkit.launch(launchOptions);
        break;
      default:
        this.browser = await chromium.launch(launchOptions);
    }

    this.log.success('Browser launched');
  }

  /**
   * Create virtual user workers
   */
  private async createWorkers(): Promise<void> {
    this.log.info(`Creating ${this.config.vusers} virtual users`);

    if (!this.browser) {
      throw new Error('Browser not launched');
    }

    const workerPromises: Promise<void>[] = [];

    for (let i = 0; i < this.config.vusers; i++) {
      // Create browser context
      const context = await this.browser.newContext({
        viewport: this.config.viewport,
        userAgent: this.config.userAgent,
        extraHTTPHeaders: this.config.headers,
      });

      this.contexts.push(context);

      // Inject cookies if provided
      if (this.config.cookies) {
        await context.addCookies(this.config.cookies);
      }

      // Create page
      const page = await context.newPage();

      // Create worker
      const worker = new VUWorker(i, page, this.config);
      this.workers.push(worker);

      // Listen to worker events
      worker.on('result', (result: RequestResult) => {
        this.results.push(result);
        this.emit('result', result);
      });

      worker.on('error', (error: Error) => {
        this.emit('workerError', { workerId: i, error });
      });

      // Start worker
      workerPromises.push(worker.run());
    }

    this.log.success(`Created ${this.config.vusers} virtual users`);

    // Don't wait for workers to complete here
    // They will run until stopped
    Promise.all(workerPromises).catch((error) => {
      this.log.error('Worker error', error);
    });
  }

  /**
   * Wait for test completion
   */
  private async waitForCompletion(): Promise<void> {
    this.log.info(`Running test for ${this.config.duration} seconds`);

    const endTime = Date.now() + this.config.duration * 1000;

    while (Date.now() < endTime && !this.stopRequested) {
      await sleep(1000);

      // Emit progress event
      const elapsed = Date.now() - this.startTime;
      const remaining = Math.max(0, endTime - Date.now());
      const progress = Math.min(100, (elapsed / (this.config.duration * 1000)) * 100);

      this.emit('progress', {
        elapsed,
        remaining,
        progress,
        sampleCount: this.results.length,
      });
    }
  }

  /**
   * Stop all workers
   */
  private async stopAllWorkers(): Promise<void> {
    this.log.info('Stopping all workers');

    await Promise.all(this.workers.map((worker) => worker.stop()));

    this.log.success('All workers stopped');
  }

  /**
   * Close browser
   */
  private async closeBrowser(): Promise<void> {
    this.log.info('Closing browser');

    // Close all contexts
    await Promise.all(this.contexts.map((context) => context.close()));

    // Close browser
    if (this.browser) {
      await this.browser.close();
    }

    this.log.success('Browser closed');
  }

  /**
   * Build test result
   */
  private buildResult(): TestResult {
    const duration = this.endTime - this.startTime;
    const summary = this.calculateSummary(duration);
    const metrics = this.calculateMetrics();

    return {
      config: this.config,
      startTime: this.startTime,
      endTime: this.endTime,
      duration,
      samples: this.results,
      summary,
      metrics,
    };
  }

  /**
   * Calculate test summary
   */
  private calculateSummary(duration: number): TestSummary {
    const totalSamples = this.results.length;
    const validSamples = this.results.filter((r) => r.success).length;
    const failedSamples = totalSamples - validSamples;
    const successRate = totalSamples > 0 ? validSamples / totalSamples : 0;
    const rps = (totalSamples / duration) * 1000;

    const responseTimes = this.results
      .filter((r) => r.success)
      .map((r) => r.responseTime);

    const stats = calculateStats(responseTimes);

    return {
      totalSamples,
      validSamples,
      failedSamples,
      successRate,
      duration,
      rps,
      avgResponseTime: stats.mean,
      medianResponseTime: stats.median,
      p95ResponseTime: stats.p95,
      p99ResponseTime: stats.p99,
    };
  }

  /**
   * Calculate metrics statistics
   */
  private calculateMetrics(): MetricsStats {
    const validResults = this.results.filter((r) => r.success);

    return {
      responseTime: calculateStats(validResults.map((r) => r.responseTime)),
      serverResponseTime: calculateStats(
        validResults.map((r) => r.serverResponseTime).filter((v): v is number => v !== undefined),
      ),
      networkTime: calculateStats(
        validResults.map((r) => r.networkTime).filter((v): v is number => v !== undefined),
      ),
      domContentLoaded: calculateStats(
        validResults.map((r) => r.domContentLoaded).filter((v): v is number => v !== undefined),
      ),
      load: calculateStats(
        validResults.map((r) => r.load).filter((v): v is number => v !== undefined),
      ),
      finishTime: calculateStats(
        validResults.map((r) => r.finishTime).filter((v): v is number => v !== undefined),
      ),
      fcp: calculateStats(
        validResults.map((r) => r.fcp).filter((v): v is number => v !== undefined),
      ),
      lcp: calculateStats(
        validResults.map((r) => r.lcp).filter((v): v is number => v !== undefined),
      ),
      tti: calculateStats(
        validResults.map((r) => r.tti).filter((v): v is number => v !== undefined),
      ),
    };
  }

  /**
   * Request stop
   */
  stop(): void {
    this.log.info('Stop requested');
    this.stopRequested = true;
  }

  /**
   * Get current results
   */
  getResults(): RequestResult[] {
    return [...this.results];
  }

  /**
   * Get worker count
   */
  getWorkerCount(): number {
    return this.workers.length;
  }
}

