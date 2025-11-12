const { PerformanceRunner } = require('../dist/core/runner');

async function main() {
  console.log('Starting resource loading verification test...\n');
  
  const config = {
    url: 'http://localhost:8002/A7/1/1',
    vusers: 1,
    duration: 5,
    samplingInterval: 2,
    timeout: 30,
    headless: true,
    browser: 'chromium',
    outputFormat: 'json',
    useTUI: false,
  };

  const runner = new PerformanceRunner(config);

  let sampleCount = 0;

  runner.on('result', (result) => {
    sampleCount++;
    
    if (sampleCount === 1) {
      console.log('First Sample Metrics:');
      console.log('  Response Time:', result.responseTime, 'ms');
      console.log('  TTFB (Server Response):', result.serverResponseTime, 'ms');
      console.log('  Network Time:', result.networkTime, 'ms');
      console.log('  DOM Content Loaded:', result.domContentLoaded, 'ms');
      console.log('  Load Event:', result.load, 'ms');
      console.log('  Finish Time:', result.finishTime, 'ms');
      console.log('  FCP:', result.fcp, 'ms');
      console.log('  LCP:', result.lcp, 'ms');
      console.log('  TTI:', result.tti, 'ms');
      console.log('\nKey Indicators:');
      console.log('  - If "Load Event" > "DOM Content Loaded": Resources are being loaded ✓');
      console.log('  - If "Finish Time" > "Load Event": All resources loaded ✓');
      console.log('  - If "Network Time" includes resource loading time ✓');
      console.log('');
    }
  });

  runner.on('complete', (result) => {
    console.log('\n=== Test Summary ===');
    console.log('Total samples:', result.summary.totalSamples);
    console.log('\nAverage Metrics:');
    console.log('  Response Time:', result.metrics.responseTime.mean.toFixed(2), 'ms');
    console.log('  TTFB:', result.metrics.serverResponseTime.mean.toFixed(2), 'ms');
    console.log('  Network Time:', result.metrics.networkTime.mean.toFixed(2), 'ms');
    console.log('  DOM Content Loaded:', result.metrics.domContentLoaded.mean.toFixed(2), 'ms');
    console.log('  Load Event:', result.metrics.load.mean.toFixed(2), 'ms');
    console.log('  Finish Time:', result.metrics.finishTime.mean.toFixed(2), 'ms');
    
    console.log('\n=== Resource Loading Verification ===');
    const loadTime = result.metrics.load.mean;
    const domTime = result.metrics.domContentLoaded.mean;
    const finishTime = result.metrics.finishTime.mean;
    
    if (loadTime > domTime) {
      console.log('✓ Load Event > DOM Content Loaded');
      console.log('  This indicates resources (JS, CSS, images) are being loaded');
      console.log('  Time difference:', (loadTime - domTime).toFixed(2), 'ms');
    } else {
      console.log('✗ Load Event <= DOM Content Loaded');
      console.log('  WARNING: Resources may not be fully loaded!');
    }
    
    if (finishTime > loadTime) {
      console.log('✓ Finish Time > Load Event');
      console.log('  This indicates all resources completed loading');
      console.log('  Time difference:', (finishTime - loadTime).toFixed(2), 'ms');
    }
    
    console.log('\nConclusion:');
    if (loadTime > domTime && finishTime >= loadTime) {
      console.log('✓ Page resources are being FULLY loaded (including JS, CSS, XHR, etc.)');
    } else {
      console.log('✗ Page resources may NOT be fully loaded');
    }
  });

  try {
    await runner.run();
  } catch (error) {
    console.error('Test failed:', error);
  }
}

main();

