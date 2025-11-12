const { PerformanceRunner } = require('../dist/core/runner');

async function main() {
  console.log('Starting timing test...');

  const config = {
    url: 'http://localhost:8002/A7/1/1',
    vusers: 1,
    duration: 10,
    samplingInterval: 2,
    timeout: 30,
    headless: true,
    browser: 'chromium',
    outputFormat: 'json',
    useTUI: false,
  };

  const runner = new PerformanceRunner(config);

  // Track timing
  let startTime = Date.now();
  let lastSampleTime = startTime;
  let sampleCount = 0;

  runner.on('start', () => {
    console.log('\n=== Test Started ===');
    startTime = Date.now();
    lastSampleTime = startTime;
  });

  runner.on('result', (result) => {
    const now = Date.now();
    const elapsed = now - startTime;
    const sinceLastSample = now - lastSampleTime;
    lastSampleTime = now;
    sampleCount++;

    console.log(`\n[Sample #${sampleCount}] Elapsed: ${elapsed}ms`);
    console.log(`  - Time since last sample: ${sinceLastSample}ms`);
    console.log(`  - Response time: ${result.responseTime}ms`);
    console.log(`  - Worker ID: ${result.workerId}`);
  });

  runner.on('complete', (result) => {
    const totalTime = Date.now() - startTime;
    console.log('\n=== Test Completed ===');
    console.log(`Total time: ${totalTime}ms`);
    console.log(`Total samples: ${result.summary.totalSamples}`);
    if (result.summary.totalSamples > 0) {
      console.log(`Average time per sample: ${(totalTime / result.summary.totalSamples).toFixed(2)}ms`);
      console.log(`Theoretical max samples (if instant): ${Math.floor(totalTime / result.metrics.responseTime.mean)}`);
    }
  });

  try {
    await runner.run();
  } catch (error) {
    console.error('Test failed:', error);
  }
}

main();

