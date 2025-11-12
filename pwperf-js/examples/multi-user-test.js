#!/usr/bin/env node

/**
 * Multi-User Test - Test with multiple virtual users
 */

const { PerformanceRunner } = require('../dist/core/runner');
const { logger } = require('../dist/utils/logger');

async function main() {
  console.log('=== Multi-User Performance Test ===\n');

  const config = {
    url: 'https://example.com',
    vusers: 3,
    duration: 20, // 20 seconds
    samplingInterval: 2, // Sample every 2 seconds
    browser: 'chromium',
    headless: true,
    viewport: {
      width: 1920,
      height: 1080,
    },
    timeout: 30,
    outputFormat: 'json',
    useTUI: false,
  };

  const runner = new PerformanceRunner(config);
  
  let resultCount = 0;
  const workerResults = {};

  // Listen to events
  runner.on('start', () => {
    console.log('✓ Test started');
    console.log(`  URL: ${config.url}`);
    console.log(`  Virtual Users: ${config.vusers}`);
    console.log(`  Duration: ${config.duration}s`);
    console.log(`  Sampling Interval: ${config.samplingInterval}s`);
    console.log('');
  });

  runner.on('result', (result) => {
    resultCount++;
    if (!workerResults[result.workerId]) {
      workerResults[result.workerId] = 0;
    }
    workerResults[result.workerId]++;
    
    const status = result.success ? '✓' : '✗';
    console.log(`${status} Sample #${resultCount} [Worker ${result.workerId}]: ${result.responseTime}ms (TTFB: ${result.serverResponseTime?.toFixed(0) || 'N/A'}ms)`);
  });

  runner.on('complete', () => {
    console.log('\n✓ Test completed\n');
  });

  runner.on('error', (error) => {
    console.log('✗ Error:', error.message);
  });

  try {
    const result = await runner.run();
    
    console.log('=== Test Summary ===');
    console.log(`Total Samples: ${result.summary.totalSamples}`);
    console.log(`Valid Samples: ${result.summary.validSamples}`);
    console.log(`Failed Samples: ${result.summary.failedSamples}`);
    console.log(`Success Rate: ${(result.summary.successRate * 100).toFixed(2)}%`);
    console.log(`Duration: ${(result.summary.duration / 1000).toFixed(2)}s`);
    console.log(`RPS: ${result.summary.rps.toFixed(2)}`);
    
    console.log('\n=== Worker Distribution ===');
    Object.keys(workerResults).forEach(workerId => {
      console.log(`Worker ${workerId}: ${workerResults[workerId]} samples`);
    });
    
    if (result.summary.validSamples > 0) {
      console.log('\n=== Performance Metrics ===');
      
      console.log('Response Time:');
      console.log(`  Mean: ${result.metrics.responseTime.mean.toFixed(2)}ms`);
      console.log(`  Median: ${result.metrics.responseTime.median.toFixed(2)}ms`);
      console.log(`  P95: ${result.metrics.responseTime.p95.toFixed(2)}ms`);
      console.log(`  P99: ${result.metrics.responseTime.p99.toFixed(2)}ms`);
      
      if (result.metrics.serverResponseTime.count > 0) {
        console.log('\nServer Response Time (TTFB):');
        console.log(`  Mean: ${result.metrics.serverResponseTime.mean.toFixed(2)}ms`);
        console.log(`  Median: ${result.metrics.serverResponseTime.median.toFixed(2)}ms`);
        console.log(`  P95: ${result.metrics.serverResponseTime.p95.toFixed(2)}ms`);
        console.log(`  P99: ${result.metrics.serverResponseTime.p99.toFixed(2)}ms`);
      }
      
      if (result.metrics.fcp.count > 0) {
        console.log('\nFirst Contentful Paint (FCP):');
        console.log(`  Mean: ${result.metrics.fcp.mean.toFixed(2)}ms`);
        console.log(`  Median: ${result.metrics.fcp.median.toFixed(2)}ms`);
        console.log(`  P95: ${result.metrics.fcp.p95.toFixed(2)}ms`);
      }
      
      if (result.metrics.lcp.count > 0) {
        console.log('\nLargest Contentful Paint (LCP):');
        console.log(`  Mean: ${result.metrics.lcp.mean.toFixed(2)}ms`);
        console.log(`  Median: ${result.metrics.lcp.median.toFixed(2)}ms`);
        console.log(`  P95: ${result.metrics.lcp.p95.toFixed(2)}ms`);
      }
      
      if (result.metrics.tti.count > 0) {
        console.log('\nTime to Interactive (TTI):');
        console.log(`  Mean: ${result.metrics.tti.mean.toFixed(2)}ms`);
        console.log(`  Median: ${result.metrics.tti.median.toFixed(2)}ms`);
        console.log(`  P95: ${result.metrics.tti.p95.toFixed(2)}ms`);
      }
      
      if (result.metrics.domContentLoaded.count > 0) {
        console.log('\nDOM Content Loaded:');
        console.log(`  Mean: ${result.metrics.domContentLoaded.mean.toFixed(2)}ms`);
        console.log(`  Median: ${result.metrics.domContentLoaded.median.toFixed(2)}ms`);
        console.log(`  P95: ${result.metrics.domContentLoaded.p95.toFixed(2)}ms`);
      }
    }
    
    console.log('\n✓ Test completed successfully!');
    process.exit(0);
  } catch (error) {
    console.error('\n✗ Test Failed');
    console.error('Error:', error.message);
    process.exit(1);
  }
}

main();

