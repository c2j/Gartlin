/**
 * TUI Mode Example
 * 
 * This example demonstrates how to run a performance test with TUI (Terminal User Interface) mode.
 * 
 * Usage:
 *   node examples/tui-test.js
 * 
 * Or using the CLI:
 *   pwperf run --url https://example.com --vusers 3 --duration 30 --tui
 */

const { PerformanceRunner } = require('../dist/core/runner');
const { TUIRenderer } = require('../dist/tui/renderer');

async function main() {
  console.log('Starting TUI Performance Test...');
  console.log('Press Ctrl+C or "q" to quit\n');

  // Wait a moment for user to read
  await new Promise(resolve => setTimeout(resolve, 1000));

  // Configuration
  const config = {
    url: 'https://example.com',
    vusers: 3,
    duration: 30,
    samplingInterval: 2,
    timeout: 30,
    headless: true,
    useTUI: true,
    browser: 'chromium',
  };

  // Create runner
  const runner = new PerformanceRunner(config);

  // Create TUI renderer
  const tui = new TUIRenderer(runner);

  // Start TUI
  tui.start();

  try {
    // Run test
    await runner.run();
    
    console.log('\nTest completed successfully!');
  } catch (error) {
    console.error('\nTest failed:', error.message);
    process.exit(1);
  }
}

// Run the test
main().catch(error => {
  console.error('Fatal error:', error);
  process.exit(1);
});

