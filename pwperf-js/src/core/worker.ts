import { Page } from 'playwright';
import { EventEmitter } from 'events';
import { TestConfig } from '../types/config';
import { RequestResult } from '../types/result';
import { MetricCollector } from './collector';
import { logger } from '../utils/logger';
import { sleep } from '../utils/helpers';

/**
 * Virtual User Worker
 * Represents a single virtual user performing requests
 */
export class VUWorker extends EventEmitter {
  private workerId: number;
  private page: Page;
  private config: TestConfig;
  private collector: MetricCollector;
  private shouldStop = false;
  private requestCount = 0;
  private errorCount = 0;
  private log;

  constructor(workerId: number, page: Page, config: TestConfig) {
    super();
    this.workerId = workerId;
    this.page = page;
    this.config = config;
    this.collector = new MetricCollector(page);
    this.log = logger.child(`Worker-${workerId}`);
  }

  /**
   * Run the worker
   */
  async run(): Promise<void> {
    this.log.debug('Worker starting');

    try {
      // Initial page load
      try {
        const result = await this.performInitialLoad();
        this.emit('result', result);
        this.requestCount++;
      } catch (error) {
          this.errorCount++;
          this.log.error('InitialLoad Request failed', error);
          this.emit('error', error);

          // Small delay on error to avoid hammering the server
          
      }  
      await sleep(this.config.samplingInterval * 1000);
      // Test loop - execute requests as fast as possible
      while (!this.shouldStop) {
        try {
          const result = await this.performRequest();
          this.emit('result', result);
          this.requestCount++;

          // No delay - execute next request immediately
          // This allows the worker to run at maximum throughput
        } catch (error) {
          this.errorCount++;
          this.log.error('Request failed', error);
          this.emit('error', error);

          // Small delay on error to avoid hammering the server
          
        }
        await sleep(this.config.samplingInterval * 1000);
      }

      this.log.debug(`Worker stopped. Completed ${this.requestCount} requests, ${this.errorCount} errors`);
    } catch (error) {
      this.log.error('Worker failed', error);
      this.emit('error', error);
    }
  }

  /**
   * Perform initial page load
   */
  private async performInitialLoad(): Promise<RequestResult> {
    const startTime = Date.now();
    let success = true;
    let statusCode: number | undefined;
    let error: string | undefined;
    let errorStack: string | undefined;
    
    this.log.debug(`Loading initial page: ${this.config.url}`);

    try {
      const response = await this.page.goto(this.config.url, {
        waitUntil: 'networkidle',  // Wait for network to be idle (all resources including XHR)
        timeout: this.config.timeout * 1000,
      });

      this.log.debug('Initial page loaded successfully');
      if (response) {
        statusCode = response.status();

        // Check if response is successful
        if (statusCode >= 400) {
          success = false;
          error = `HTTP ${statusCode}`;
        }
      }
    } catch (err) {
      success = false;
      if (err instanceof Error) {
        error = err.message;
        errorStack = err.stack;
      } else {
        error = String(err);
      }
      this.log.error('Initial page load failed', error);
      // throw error;
    }

    const endTime = Date.now();
    const responseTime = endTime - startTime;

    // Collect metrics if request was successful
    let metrics = {};
    if (success) {
      try {
        metrics = await this.collector.collect();
        this.log.debug('Metrics collected successfully');
      } catch (err) {
        this.log.warn('Failed to collect metrics', err);
      }
    }

    return {
      timestamp: startTime,
      workerId: this.workerId,
      success,
      statusCode,
      responseTime,
      error,
      errorStack,
      ...metrics,
    };
  }

  /**
   * Perform a single request
   */
  private async performRequest(): Promise<RequestResult> {
    const startTime = Date.now();
    let success = true;
    let statusCode: number | undefined;
    let error: string | undefined;
    let errorStack: string | undefined;

    try {
      this.log.debug(`[Worker ${this.workerId}] Starting reload at ${Date.now() - startTime}ms`);

      // Reload the page and wait for network idle (including all resources and XHR)
      // const response = await this.page.reload({
      //   waitUntil: 'networkidle',  // Wait for network to be idle to ensure all resources including XHR are loaded
      //   timeout: this.config.timeout * 1000,
      // });
      const response = await this.page.goto(this.config.url, {
        waitUntil: 'networkidle',  // Wait for network to be idle (all resources including XHR)
        timeout: this.config.timeout * 1000,
      });

      this.log.debug(`[Worker ${this.workerId}] Reload completed at ${Date.now() - startTime}ms`);

      if (response) {
        statusCode = response.status();

        // Check if response is successful
        if (statusCode >= 400) {
          success = false;
          error = `HTTP ${statusCode}`;
        }
      }

      // Metrics should be available immediately after network idle
      // No need to wait
    } catch (err) {
      success = false;
      if (err instanceof Error) {
        error = err.message;
        errorStack = err.stack;
      } else {
        error = String(err);
      }
      this.log.debug(`Request failed: ${error}`);
    }

    const endTime = Date.now();
    const responseTime = endTime - startTime;

    // Collect metrics if request was successful
    let metrics = {};
    if (success) {
      try {
        metrics = await this.collector.collect();
        this.log.debug('Metrics collected successfully');
      } catch (err) {
        this.log.warn('Failed to collect metrics', err);
      }
    }

    return {
      timestamp: startTime,
      workerId: this.workerId,
      success,
      statusCode,
      responseTime,
      error,
      errorStack,
      ...metrics,
    };
  }

  /**
   * Stop the worker
   */
  async stop(): Promise<void> {
    this.log.debug('Stopping worker');
    this.shouldStop = true;

    try {
      await this.page.close();
    } catch (error) {
      this.log.error('Failed to close page', error);
    }
  }

  /**
   * Get worker statistics
   */
  getStats(): {
    workerId: number;
    requestCount: number;
    errorCount: number;
    successRate: number;
  } {
    return {
      workerId: this.workerId,
      requestCount: this.requestCount,
      errorCount: this.errorCount,
      successRate: this.requestCount > 0 ? (this.requestCount - this.errorCount) / this.requestCount : 0,
    };
  }

  /**
   * Check if worker is running
   */
  isRunning(): boolean {
    return !this.shouldStop;
  }

  /**
   * Get worker ID
   */
  getId(): number {
    return this.workerId;
  }
}

