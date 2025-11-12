#!/usr/bin/env node

/**
 * Basic Performance Test Example
 * 
 * This example demonstrates how to run a simple performance test
 * using pwperf-js programmatically.
 */

const { PerformanceRunner } = require('../dist/core/runner');
const { logger } = require('../dist/utils/logger');

async function main() {
  // Set log level to DEBUG to see more details
  logger.setLevel('DEBUG');

  logger.info('Starting basic performance test...');

  const config = {
    url: 'https://example.com',
    vusers: 1,
    duration: 20, // 20 seconds
    samplingInterval: 3, // Sample every 3 seconds
    browser: 'chromium',
    headless: true,
    viewport: {
      width: 1920,
      height: 1080,
    },
    timeout: 30,
    outputFormat: 'json',
    useTUI: false,
    thresholds: {
      ttfb: 1000,
      fcp: 2000,
      lcp: 3000,
      tti: 5000,
      dcl: 3000,
      finish: 5000,
    },
  };

  const runner = new PerformanceRunner(config);

  // Listen to events
  runner.on('start', () => {
    logger.info('Test started');
  });

  runner.on('progress', (data) => {
    if (data && data.completedRequests !== undefined) {
      logger.info(`Progress: ${data.completedRequests}/${data.totalRequests || '?'} requests completed`);
    }
  });

  runner.on('result', (result) => {
    if (result && result.metrics) {
      logger.debug(`Request completed: TTFB=${result.metrics.ttfb || 'N/A'}ms`);
    }
  });

  runner.on('complete', (result) => {
    logger.info('Test completed!');
    if (result && result.summary) {
      logger.info(`Total requests: ${result.summary.totalRequests || 0}`);
      logger.info(`Success rate: ${(result.summary.successRate || 0).toFixed(2)}%`);
      if (result.summary.metrics && result.summary.metrics.ttfb) {
        logger.info(`Average TTFB: ${result.summary.metrics.ttfb.mean.toFixed(2)}ms`);
        logger.info(`Average FCP: ${result.summary.metrics.fcp.mean.toFixed(2)}ms`);
        logger.info(`Average LCP: ${result.summary.metrics.lcp.mean.toFixed(2)}ms`);
      }
    }
  });

  runner.on('error', (error) => {
    logger.error('Test error:', error);
  });

  try {
    const result = await runner.run();
    
    // Display summary
    console.log('\n=== Test Summary ===');
    console.log(`URL: ${config.url}`);
    console.log(`Virtual Users: ${config.vusers}`);
    console.log(`Duration: ${config.duration}s`);
    console.log(`Total Requests: ${result.summary.totalRequests}`);
    console.log(`Successful: ${result.summary.successfulRequests}`);
    console.log(`Failed: ${result.summary.failedRequests}`);
    console.log(`Success Rate: ${result.summary.successRate.toFixed(2)}%`);

    if (result.summary.metrics && result.summary.metrics.ttfb) {
      console.log(`\n=== Performance Metrics ===`);
      console.log(`TTFB: ${result.summary.metrics.ttfb.mean.toFixed(2)}ms (P95: ${result.summary.metrics.ttfb.p95.toFixed(2)}ms)`);
      console.log(`FCP: ${result.summary.metrics.fcp.mean.toFixed(2)}ms (P95: ${result.summary.metrics.fcp.p95.toFixed(2)}ms)`);
      console.log(`LCP: ${result.summary.metrics.lcp.mean.toFixed(2)}ms (P95: ${result.summary.metrics.lcp.p95.toFixed(2)}ms)`);
      console.log(`TTI: ${result.summary.metrics.tti.mean.toFixed(2)}ms (P95: ${result.summary.metrics.tti.p95.toFixed(2)}ms)`);
      console.log(`DCL: ${result.summary.metrics.dcl.mean.toFixed(2)}ms (P95: ${result.summary.metrics.dcl.p95.toFixed(2)}ms)`);
      console.log(`Finish: ${result.summary.metrics.finish.mean.toFixed(2)}ms (P95: ${result.summary.metrics.finish.p95.toFixed(2)}ms)`);
    }
    
    process.exit(0);
  } catch (error) {
    logger.error('Test failed:', error);
    process.exit(1);
  }
}

main();

