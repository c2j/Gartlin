#!/usr/bin/env node

/**
 * Debug Test - Simple test to debug the core functionality
 */

const { PerformanceRunner } = require('../dist/core/runner');
const { logger } = require('../dist/utils/logger');

async function main() {
  // Set log level to DEBUG
  logger.setLevel('DEBUG');
  
  console.log('=== Starting Debug Test ===\n');

  const config = {
    url: 'https://example.com',
    vusers: 1,
    duration: 15, // 15 seconds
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
  };

  const runner = new PerformanceRunner(config);
  
  let resultCount = 0;

  // Listen to events
  runner.on('start', () => {
    console.log('[EVENT] Test started');
  });

  runner.on('result', (result) => {
    resultCount++;
    console.log(`[EVENT] Result #${resultCount} received:`, {
      workerId: result.workerId,
      success: result.success,
      statusCode: result.statusCode,
      responseTime: result.responseTime,
      serverResponseTime: result.serverResponseTime,
      fcp: result.fcp,
      lcp: result.lcp,
    });
  });

  runner.on('complete', (result) => {
    console.log('[EVENT] Test completed');
  });

  runner.on('error', (error) => {
    console.log('[EVENT] Error:', error.message);
  });

  runner.on('workerError', (data) => {
    console.log(`[EVENT] Worker ${data.workerId} error:`, data.error.message);
  });

  try {
    console.log('Starting test run...\n');
    const result = await runner.run();
    
    console.log('\n=== Test Results ===');
    console.log('Total samples:', result.summary.totalSamples);
    console.log('Valid samples:', result.summary.validSamples);
    console.log('Failed samples:', result.summary.failedSamples);
    console.log('Success rate:', (result.summary.successRate * 100).toFixed(2) + '%');
    console.log('Duration:', result.summary.duration + 'ms');
    console.log('RPS:', result.summary.rps.toFixed(2));
    
    if (result.summary.validSamples > 0) {
      console.log('\n=== Performance Metrics ===');
      console.log('Response Time:', {
        mean: result.metrics.responseTime.mean.toFixed(2) + 'ms',
        p95: result.metrics.responseTime.p95.toFixed(2) + 'ms',
      });
      
      if (result.metrics.serverResponseTime.count > 0) {
        console.log('Server Response Time (TTFB):', {
          mean: result.metrics.serverResponseTime.mean.toFixed(2) + 'ms',
          p95: result.metrics.serverResponseTime.p95.toFixed(2) + 'ms',
        });
      }
      
      if (result.metrics.fcp.count > 0) {
        console.log('FCP:', {
          mean: result.metrics.fcp.mean.toFixed(2) + 'ms',
          p95: result.metrics.fcp.p95.toFixed(2) + 'ms',
        });
      }
      
      if (result.metrics.lcp.count > 0) {
        console.log('LCP:', {
          mean: result.metrics.lcp.mean.toFixed(2) + 'ms',
          p95: result.metrics.lcp.p95.toFixed(2) + 'ms',
        });
      }
    }
    
    console.log('\n=== Raw Samples ===');
    result.samples.forEach((sample, i) => {
      console.log(`Sample ${i + 1}:`, {
        success: sample.success,
        responseTime: sample.responseTime,
        serverResponseTime: sample.serverResponseTime,
        error: sample.error,
      });
    });
    
    process.exit(0);
  } catch (error) {
    console.error('\n=== Test Failed ===');
    console.error('Error:', error.message);
    console.error('Stack:', error.stack);
    process.exit(1);
  }
}

main();

