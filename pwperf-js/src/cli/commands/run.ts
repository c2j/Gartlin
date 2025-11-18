import { TestConfig } from '../../types/config';
import { PerformanceRunner } from '../../core/runner';
import { TUIRenderer } from '../../tui/renderer';
import { validateConfig } from '../../utils/validator';
import { logger, LogLevel } from '../../utils/logger';
import { formatDuration } from '../../utils/helpers';
import { ResourceExporter } from '../../reporters/resource-exporter';
import chalk from 'chalk';
import * as fs from 'fs';

/**
 * Run command options
 */
interface RunOptions {
  url: string;
  vusers: string;
  duration: string;
  interval: string;
  timeout: string;
  headless: boolean;
  tui: boolean;
  output?: string;
  format: string;
  browser: string;
  device?: string;
  viewport?: string;
  userAgent?: string;
  debug?: boolean;
  exportResources?: boolean;
  resourceSamplingRate?: string;
  resourceTypes?: string;
}

/**
 * Run command handler
 */
export async function runCommand(options: RunOptions): Promise<void> {
  try {
    // Set log level
    if (options.debug) {
      logger.setLevel(LogLevel.DEBUG);
    }

    logger.info(chalk.bold.cyan('Pwperf V2.0 - Performance Testing Tool'));
    logger.info('');

    // Parse and validate configuration
    const config = parseConfig(options);
    validateConfig(config);

    // Display configuration
    displayConfig(config);

    // Create runner
    const runner = new PerformanceRunner(config);

    // Check if TUI should be used
    if (config.useTUI) {
      // Disable logger BEFORE starting TUI to prevent any output
      const originalLevel = logger.getLevel();
      logger.setLevel(LogLevel.SILENT);

      // Use TUI mode
      await runWithTUI(runner, config, originalLevel);
    } else {
      // Use standard CLI mode
      setupEventListeners(runner);

      logger.info(chalk.bold('Starting performance test...'));
      logger.info('');

      const result = await runner.run();

      // Display results
      displayResults(result);

      // Export resource details if enabled
      if (config.collectResourceDetails) {
        exportResourceDetails(result, config);
      }

      // Save results if output specified
      if (config.outputFile) {
        logger.info('');
        logger.info(`Saving results to ${config.outputFile}...`);
        // TODO: Implement report generation
        logger.warn('Report generation not yet implemented');
      }
    }

    // Exit with success
    process.exit(0);
  } catch (error) {
    logger.error('Test failed', error);
    process.exit(1);
  }
}

/**
 * Parse configuration from command line options
 */
function parseConfig(options: RunOptions): TestConfig {
  const config: TestConfig = {
    url: options.url,
    vusers: parseInt(options.vusers, 10),
    duration: parseInt(options.duration, 10),
    samplingInterval: parseInt(options.interval, 10),
    timeout: parseInt(options.timeout, 10),
    headless: options.headless,
    useTUI: options.tui && process.stdout.isTTY,
    outputFile: options.output,
    outputFormat: options.format as 'html' | 'json' | 'pdf',
    browser: options.browser as 'chromium' | 'firefox' | 'webkit',
  };

  // Parse viewport
  if (options.viewport) {
    const [width, height] = options.viewport.split('x').map((v) => parseInt(v, 10));
    if (width && height) {
      config.viewport = { width, height };
    }
  }

  // Set user agent
  if (options.userAgent) {
    config.userAgent = options.userAgent;
  }

  // Resource collection options
  if (options.exportResources) {
    config.collectResourceDetails = true;
  }

  if (options.resourceSamplingRate) {
    config.resourceSamplingRate = parseInt(options.resourceSamplingRate, 10);
  }

  if (options.resourceTypes) {
    config.resourceTypeFilter = options.resourceTypes.split(',').map((t) => t.trim());
  }

  return config;
}

/**
 * Run test with TUI
 */
async function runWithTUI(runner: PerformanceRunner, config: TestConfig, originalLevel: LogLevel): Promise<void> {
  // Create TUI renderer
  const tui = new TUIRenderer(runner);

  // Start TUI
  tui.start();

  // Run test
  let result;
  try {
    result = await runner.run();
  } catch (error) {
    // TUI will handle the error display
    throw error;
  } finally {
    // Restore logger level after TUI exits
    logger.setLevel(originalLevel);
  }

  // Display summary after TUI exits
  if (result) {
    displayResults(result);

    // Export resource details if enabled
    if (config.collectResourceDetails) {
      exportResourceDetails(result, config);
    }

    // Save results if output specified
    if (config.outputFile) {
      logger.info('');
      logger.info(`Saving results to ${config.outputFile}...`);
      // TODO: Implement report generation
      logger.warn('Report generation not yet implemented');
    }
  }
}

/**
 * Display configuration
 */
function displayConfig(config: TestConfig): void {
  logger.info(chalk.bold('Test Configuration:'));
  logger.info(`  URL:              ${chalk.cyan(config.url)}`);
  logger.info(`  Virtual Users:    ${chalk.yellow(config.vusers)}`);
  logger.info(`  Duration:         ${chalk.yellow(config.duration)}s`);
  logger.info(`  Sampling Interval: ${chalk.yellow(config.samplingInterval)}s`);
  logger.info(`  Timeout:          ${chalk.yellow(config.timeout)}s`);
  logger.info(`  Browser:          ${chalk.yellow(config.browser || 'chromium')}`);
  logger.info(`  Headless:         ${chalk.yellow(config.headless ? 'Yes' : 'No')}`);
  if (config.viewport) {
    logger.info(
      `  Viewport:         ${chalk.yellow(`${config.viewport.width}x${config.viewport.height}`)}`,
    );
  }
  logger.info('');
}

/**
 * Set up event listeners for runner
 */
function setupEventListeners(runner: PerformanceRunner): void {
  let lastProgress = 0;

  runner.on('start', () => {
    logger.debug('Test started');
  });

  runner.on('progress', (data: { elapsed: number; remaining: number; progress: number; sampleCount: number }) => {
    // Only log progress every 10%
    const progress = Math.floor(data.progress / 10) * 10;
    if (progress > lastProgress) {
      lastProgress = progress;
      logger.info(
        `Progress: ${chalk.yellow(`${progress}%`)} | ` +
          `Elapsed: ${chalk.cyan(formatDuration(data.elapsed))} | ` +
          `Remaining: ${chalk.cyan(formatDuration(data.remaining))} | ` +
          `Samples: ${chalk.green(data.sampleCount)}`,
      );
    }
  });

  runner.on('result', () => {
    // Individual results are logged in debug mode
    logger.debug('Sample collected');
  });

  runner.on('workerError', (data: { workerId: number; error: Error }) => {
    logger.warn(`Worker ${data.workerId} error: ${data.error.message}`);
  });

  runner.on('complete', () => {
    logger.debug('Test completed');
  });

  runner.on('error', (error: Error) => {
    logger.error('Runner error', error);
  });
}

/**
 * Display test results
 */
function displayResults(result: any): void {
  logger.info('');
  logger.info(chalk.bold.green('✓ Test Completed!'));
  logger.info('');

  logger.info(chalk.bold('Summary:'));
  logger.info(`  Total Samples:    ${chalk.cyan(result.summary.totalSamples)}`);
  logger.info(`  Valid Samples:    ${chalk.green(result.summary.validSamples)}`);
  logger.info(`  Failed Samples:   ${chalk.red(result.summary.failedSamples)}`);
  logger.info(
    `  Success Rate:     ${chalk.yellow((result.summary.successRate * 100).toFixed(2) + '%')}`,
  );
  logger.info(`  Duration:         ${chalk.cyan(formatDuration(result.duration))}`);
  logger.info(`  RPS:              ${chalk.yellow(result.summary.rps.toFixed(2))}`);
  logger.info('');

  logger.info(chalk.bold('Response Time Statistics:'));
  logger.info(`  Mean:             ${chalk.cyan(result.summary.avgResponseTime.toFixed(2))}ms`);
  logger.info(`  Median:           ${chalk.cyan(result.summary.medianResponseTime.toFixed(2))}ms`);
  logger.info(`  P95:              ${chalk.yellow(result.summary.p95ResponseTime.toFixed(2))}ms`);
  logger.info(`  P99:              ${chalk.yellow(result.summary.p99ResponseTime.toFixed(2))}ms`);
  logger.info('');

  // Display other metrics if available
  if (result.metrics.serverResponseTime.count > 0) {
    logger.info(chalk.bold('Server Response Time (TTFB):'));
    logger.info(`  Mean:             ${chalk.cyan(result.metrics.serverResponseTime.mean.toFixed(2))}ms`);
    logger.info(`  P95:              ${chalk.yellow(result.metrics.serverResponseTime.p95.toFixed(2))}ms`);
    logger.info('');
  }

  if (result.metrics.load.count > 0) {
    logger.info(chalk.bold('Load Time:'));
    logger.info(`  Mean:             ${chalk.cyan(result.metrics.load.mean.toFixed(2))}ms`);
    logger.info(`  P95:              ${chalk.yellow(result.metrics.load.p95.toFixed(2))}ms`);
    logger.info('');
  }

  if (result.metrics.fcp && result.metrics.fcp.count > 0) {
    logger.info(chalk.bold('First Contentful Paint (FCP):'));
    logger.info(`  Mean:             ${chalk.cyan(result.metrics.fcp.mean.toFixed(2))}ms`);
    logger.info(`  P95:              ${chalk.yellow(result.metrics.fcp.p95.toFixed(2))}ms`);
    logger.info('');
  }

  if (result.metrics.lcp && result.metrics.lcp.count > 0) {
    logger.info(chalk.bold('Largest Contentful Paint (LCP):'));
    logger.info(`  Mean:             ${chalk.cyan(result.metrics.lcp.mean.toFixed(2))}ms`);
    logger.info(`  P95:              ${chalk.yellow(result.metrics.lcp.p95.toFixed(2))}ms`);
    logger.info('');
  }
}

/**
 * Export resource details to files
 */
function exportResourceDetails(result: any, config: TestConfig): void {
  const exporter = new ResourceExporter();

  // Count samples with resources
  const samplesWithResources = result.samples.filter((s: any) => s.resources && s.resources.length > 0);

  if (samplesWithResources.length === 0) {
    logger.warn('No resource details collected. Use --export-resources to enable resource collection.');
    return;
  }

  logger.info('');
  logger.info(chalk.bold('Resource Details Export:'));
  logger.info(`  Samples with resources: ${chalk.cyan(samplesWithResources.length)}`);

  // Determine output format and file path
  const outputFormat = config.outputFormat || 'json';
  const baseFileName = config.outputFile
    ? config.outputFile.replace(/\.[^.]+$/, '')
    : `pwperf-resources-${Date.now()}`;

  try {
    if (outputFormat === 'json' || !config.outputFile) {
      // Export to JSON
      const jsonFile = `${baseFileName}-resources.json`;
      const jsonData = exporter.exportToJSON(result, true);
      fs.writeFileSync(jsonFile, jsonData, 'utf-8');
      logger.info(`  JSON exported:          ${chalk.green(jsonFile)}`);
    }

    // Always export CSV for resource details (most useful format)
    {
      // Export to CSV
      const { pageMetrics, resourceDetails } = exporter.exportToCSV(result);

      const pageMetricsFile = `${baseFileName}-page-metrics.csv`;
      fs.writeFileSync(pageMetricsFile, pageMetrics, 'utf-8');
      logger.info(`  Page metrics CSV:       ${chalk.green(pageMetricsFile)}`);

      const resourceDetailsFile = `${baseFileName}-resource-details.csv`;
      fs.writeFileSync(resourceDetailsFile, resourceDetails, 'utf-8');
      logger.info(`  Resource details CSV:   ${chalk.green(resourceDetailsFile)}`);
    }

    logger.info('');
  } catch (error) {
    logger.error('Failed to export resource details', error);
  }
}

