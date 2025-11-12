# Pwperf Quick Start Guide

Get started with Pwperf in 5 minutes!

## Prerequisites

- Node.js >= 18.0.0
- npm >= 9.0.0

## Installation

```bash
# Navigate to the pwperf-js directory
cd pwperf-js

# Install dependencies
npm install

# Build the project
npm run build

# Install Playwright browsers
npx playwright install chromium
```

## Your First Test

### Option 1: Using the CLI

```bash
# Run a simple test
node dist/cli/index.js run --url https://example.com --vusers 2 --duration 10
```

Expected output:
```
[INFO] Pwperf V2.0 - Performance Testing Tool
[INFO] Test Configuration:
[INFO]   URL:              https://example.com
[INFO]   Virtual Users:    2
[INFO]   Duration:         10s
...
[INFO] ✓ Test Completed!
[INFO] Summary:
[INFO]   Total Samples:    X
[INFO]   Success Rate:     100.00%
[INFO]   RPS:              X.XX
```

### Option 2: Using Example Scripts

```bash
# Run the basic example
node examples/basic-test.js
```

Expected output:
```
=== Test Summary ===
URL: https://example.com
Virtual Users: 2
Duration: 10s
Total Requests: X
Successful: X
Failed: 0
Success Rate: 100.00%

=== Performance Metrics ===
TTFB: XXX.XXms (P95: XXX.XXms)
FCP: XXX.XXms (P95: XXX.XXms)
LCP: XXX.XXms (P95: XXX.XXms)
...
```

## Common Use Cases

### 1. Quick Performance Check

Test a single page with minimal load:

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --vusers 1 \
  --duration 10
```

### 2. Load Testing

Simulate multiple concurrent users:

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --vusers 10 \
  --duration 60 \
  --interval 2
```

### 3. Mobile Testing

Test with mobile viewport:

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --viewport 375x667 \
  --vusers 5 \
  --duration 30
```

### 4. Debug Mode

Get detailed logging:

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --vusers 1 \
  --duration 10 \
  --debug
```

## Understanding the Results

### Key Metrics

- **TTFB (Time to First Byte)**: Server response time
  - Good: < 200ms
  - Acceptable: 200-500ms
  - Poor: > 500ms

- **FCP (First Contentful Paint)**: Time to first visible content
  - Good: < 1800ms
  - Acceptable: 1800-3000ms
  - Poor: > 3000ms

- **LCP (Largest Contentful Paint)**: Time to largest content
  - Good: < 2500ms
  - Acceptable: 2500-4000ms
  - Poor: > 4000ms

- **TTI (Time to Interactive)**: Time until page is interactive
  - Good: < 3800ms
  - Acceptable: 3800-7300ms
  - Poor: > 7300ms

### Statistics Explained

- **Mean**: Average value across all samples
- **P95**: 95% of samples are faster than this value
- **P99**: 99% of samples are faster than this value

## Programmatic Usage

Create a file `my-test.js`:

```javascript
const { PerformanceRunner } = require('./dist/core/runner');

async function runTest() {
  const config = {
    url: 'https://example.com',
    vusers: 3,
    duration: 20,
    samplingInterval: 2,
    timeout: 30,
    headless: true,
    browser: 'chromium',
    outputFormat: 'json',
    useTUI: false,
  };

  const runner = new PerformanceRunner(config);
  
  // Listen to events
  runner.on('result', (result) => {
    console.log(`Sample: ${result.responseTime}ms`);
  });

  const result = await runner.run();
  
  console.log('Test completed!');
  console.log('Success rate:', result.summary.successRate * 100 + '%');
  console.log('Average TTFB:', result.metrics.serverResponseTime.mean + 'ms');
}

runTest().catch(console.error);
```

Run it:

```bash
node my-test.js
```

## Tips for Better Results

### 1. Start Small
Begin with 1-2 virtual users to verify your setup works correctly.

### 2. Increase Gradually
Gradually increase the number of virtual users to find performance limits.

### 3. Run Multiple Times
Run tests multiple times to get consistent results.

### 4. Use Headless Mode
Always use headless mode (`--headless`) for production tests to reduce overhead.

### 5. Monitor System Resources
Keep an eye on your system's CPU and memory usage during tests.

## Troubleshooting

### Problem: "Playwright browsers not installed"

**Solution:**
```bash
npx playwright install chromium
```

### Problem: "All requests failing"

**Solution:**
1. Check if the URL is accessible
2. Increase timeout: `--timeout 60`
3. Enable debug mode: `--debug`

### Problem: "High memory usage"

**Solution:**
1. Reduce virtual users: `--vusers 5`
2. Use headless mode: `--headless`
3. Increase sampling interval: `--interval 5`

### Problem: "TypeScript compilation errors"

**Solution:**
```bash
# Clean and rebuild
rm -rf dist node_modules
npm install
npm run build
```

## Next Steps

1. **Read the full documentation**: Check out [USAGE.md](./USAGE.md) for detailed usage instructions

2. **Explore examples**: Look at the example scripts in the `examples/` directory

3. **Check implementation status**: See [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md) for current features

4. **Customize your tests**: Modify the configuration to match your needs

5. **Integrate into CI/CD**: Add performance tests to your continuous integration pipeline

## Example Test Scenarios

### Scenario 1: Homepage Performance

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --vusers 5 \
  --duration 60 \
  --interval 3
```

### Scenario 2: API Endpoint Load Test

```bash
node dist/cli/index.js run \
  --url https://api.your-site.com/endpoint \
  --vusers 20 \
  --duration 120 \
  --interval 1
```

### Scenario 3: Mobile Performance

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --viewport 375x667 \
  --vusers 3 \
  --duration 30
```

### Scenario 4: Stress Test

```bash
node dist/cli/index.js run \
  --url https://your-site.com \
  --vusers 50 \
  --duration 300 \
  --interval 2
```

## Getting Help

- Check the [README.md](./README.md) for project overview
- Read [USAGE.md](./USAGE.md) for detailed usage guide
- Review [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md) for feature status
- Open an issue on GitHub for bugs or feature requests

## What's Next?

Now that you've run your first test, you can:

1. **Customize the configuration** to match your specific needs
2. **Set up performance thresholds** to validate SLAs
3. **Integrate with CI/CD** to run tests automatically
4. **Create custom test scripts** for complex scenarios
5. **Monitor trends** by running tests regularly

Happy testing! 🚀

