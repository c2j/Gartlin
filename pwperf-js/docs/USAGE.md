# Pwperf Usage Guide

This guide provides detailed instructions on how to use Pwperf for performance testing.

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Command Line Usage](#command-line-usage)
- [Programmatic Usage](#programmatic-usage)
- [Examples](#examples)
- [Understanding Results](#understanding-results)
- [Best Practices](#best-practices)

## Installation

### Prerequisites

- Node.js >= 18.0.0
- npm >= 9.0.0

### Setup

```bash
# Clone the repository (if not already done)
cd pwperf-js

# Install dependencies
npm install

# Build the project
npm run build

# Install Playwright browsers
npx playwright install chromium
```

## Quick Start

### Running Your First Test

```bash
# Basic test with default settings (1 user, 60 seconds)
node dist/cli/index.js run --url https://example.com

# Test with 5 users for 30 seconds
node dist/cli/index.js run --url https://example.com --vusers 5 --duration 30
```

### Running Example Scripts

```bash
# Simple test with 2 users
node examples/basic-test.js

# Debug test with detailed output
node examples/debug-test.js

# Multi-user test with 3 concurrent users
node examples/multi-user-test.js
```

## Command Line Usage

### Basic Syntax

```bash
node dist/cli/index.js run [options]
```

### Common Options

| Option | Short | Description | Default | Example |
|--------|-------|-------------|---------|---------|
| `--url` | - | Target URL to test | Required | `--url https://example.com` |
| `--vusers` | `-u` | Number of virtual users | 1 | `--vusers 10` |
| `--duration` | `-d` | Test duration in seconds | 60 | `--duration 120` |
| `--interval` | `-i` | Sampling interval in seconds | 2 | `--interval 3` |
| `--timeout` | - | Request timeout in seconds | 30 | `--timeout 60` |
| `--headless` | - | Run in headless mode | true | `--headless` |
| `--no-headless` | - | Run in headed mode | - | `--no-headless` |
| `--browser` | - | Browser to use | chromium | `--browser firefox` |
| `--viewport` | - | Viewport size | - | `--viewport 1920x1080` |
| `--debug` | - | Enable debug logging | false | `--debug` |

### Example Commands

```bash
# Basic test
node dist/cli/index.js run --url https://example.com

# Load test with 10 users for 2 minutes
node dist/cli/index.js run \
  --url https://example.com \
  --vusers 10 \
  --duration 120 \
  --interval 2

# Test with custom viewport
node dist/cli/index.js run \
  --url https://example.com \
  --viewport 1920x1080 \
  --vusers 5

# Test with Firefox browser
node dist/cli/index.js run \
  --url https://example.com \
  --browser firefox \
  --vusers 3

# Debug mode with detailed logging
node dist/cli/index.js run \
  --url https://example.com \
  --debug
```

## Programmatic Usage

### Basic Example

```javascript
const { PerformanceRunner } = require('./dist/core/runner');

async function runTest() {
  const config = {
    url: 'https://example.com',
    vusers: 5,
    duration: 30,
    samplingInterval: 2,
    timeout: 30,
    headless: true,
    browser: 'chromium',
    outputFormat: 'json',
    useTUI: false,
  };

  const runner = new PerformanceRunner(config);
  const result = await runner.run();

  console.log('Test completed!');
  console.log('Success rate:', result.summary.successRate * 100 + '%');
  console.log('Average TTFB:', result.metrics.serverResponseTime.mean + 'ms');
}

runTest().catch(console.error);
```

### With Event Listeners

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
    outputFormat: 'json',
    useTUI: false,
  };

  const runner = new PerformanceRunner(config);

  // Listen to events
  runner.on('start', () => {
    console.log('Test started');
  });

  runner.on('result', (result) => {
    console.log(`Sample collected: ${result.responseTime}ms`);
  });

  runner.on('complete', (result) => {
    console.log('Test completed');
    console.log('Total samples:', result.summary.totalSamples);
  });

  runner.on('error', (error) => {
    console.error('Error:', error.message);
  });

  const result = await runner.run();
  return result;
}

runTest().catch(console.error);
```

## Examples

### Example 1: Basic Performance Test

```javascript
// examples/basic-test.js
const { PerformanceRunner } = require('../dist/core/runner');

const config = {
  url: 'https://example.com',
  vusers: 2,
  duration: 10,
  samplingInterval: 2,
  timeout: 30,
  headless: true,
  outputFormat: 'json',
  useTUI: false,
};

const runner = new PerformanceRunner(config);
const result = await runner.run();

console.log('Average Response Time:', result.metrics.responseTime.mean);
console.log('P95 Response Time:', result.metrics.responseTime.p95);
```

### Example 2: Multi-User Load Test

```javascript
// examples/multi-user-test.js
const { PerformanceRunner } = require('../dist/core/runner');

const config = {
  url: 'https://example.com',
  vusers: 10,
  duration: 60,
  samplingInterval: 3,
  timeout: 30,
  headless: true,
  outputFormat: 'json',
  useTUI: false,
};

const runner = new PerformanceRunner(config);
const result = await runner.run();

// Analyze results
console.log('=== Load Test Results ===');
console.log('Total Requests:', result.summary.totalSamples);
console.log('Success Rate:', (result.summary.successRate * 100).toFixed(2) + '%');
console.log('RPS:', result.summary.rps.toFixed(2));
console.log('Average TTFB:', result.metrics.serverResponseTime.mean.toFixed(2) + 'ms');
console.log('P95 TTFB:', result.metrics.serverResponseTime.p95.toFixed(2) + 'ms');
```

## Understanding Results

### Test Summary

The test summary includes:

- **Total Samples**: Total number of requests made
- **Valid Samples**: Number of successful requests
- **Failed Samples**: Number of failed requests
- **Success Rate**: Percentage of successful requests
- **Duration**: Total test duration in milliseconds
- **RPS**: Requests per second

### Performance Metrics

For each metric, the following statistics are provided:

- **Mean**: Average value across all samples
- **Median (P50)**: 50th percentile value
- **P90**: 90th percentile value
- **P95**: 95th percentile value
- **P99**: 99th percentile value
- **Min**: Minimum value
- **Max**: Maximum value
- **Std Dev**: Standard deviation

### Metrics Collected

- **Response Time**: Total time from request start to completion
- **Server Response Time (TTFB)**: Time to first byte from server
- **Network Time**: Total network request time
- **DOM Content Loaded**: Time until DOM is parsed
- **Load**: Time until page load event
- **Finish Time**: Time until all resources are loaded
- **FCP**: First Contentful Paint
- **LCP**: Largest Contentful Paint
- **TTI**: Time to Interactive

## Best Practices

### 1. Start Small

Begin with a small number of virtual users and short duration to verify your test setup:

```bash
node dist/cli/index.js run --url https://example.com --vusers 1 --duration 10
```

### 2. Gradually Increase Load

Increase the number of virtual users gradually to find performance bottlenecks:

```bash
# Start with 1 user
node dist/cli/index.js run --url https://example.com --vusers 1 --duration 30

# Then 5 users
node dist/cli/index.js run --url https://example.com --vusers 5 --duration 30

# Then 10 users
node dist/cli/index.js run --url https://example.com --vusers 10 --duration 30
```

### 3. Use Appropriate Sampling Intervals

- For quick tests: 1-2 seconds
- For longer tests: 3-5 seconds
- For very long tests: 5-10 seconds

### 4. Set Realistic Timeouts

Set timeouts based on your expected response times:

```bash
# For fast sites
node dist/cli/index.js run --url https://example.com --timeout 10

# For slower sites
node dist/cli/index.js run --url https://example.com --timeout 60
```

### 5. Monitor System Resources

When running tests with many virtual users, monitor your system's CPU and memory usage to ensure accurate results.

### 6. Run Multiple Tests

Run multiple tests to get consistent results and identify patterns:

```bash
# Run 3 tests and compare results
for i in {1..3}; do
  echo "Test run $i"
  node dist/cli/index.js run --url https://example.com --vusers 5 --duration 30
done
```

## Troubleshooting

### Issue: Playwright browsers not installed

**Solution**: Install Playwright browsers:

```bash
npx playwright install chromium
```

### Issue: All requests failing

**Solution**: Check if the URL is accessible and increase timeout:

```bash
node dist/cli/index.js run --url https://example.com --timeout 60 --debug
```

### Issue: High memory usage

**Solution**: Reduce the number of virtual users or use headless mode:

```bash
node dist/cli/index.js run --url https://example.com --vusers 5 --headless
```

### Issue: Inconsistent results

**Solution**: Run longer tests with more samples:

```bash
node dist/cli/index.js run --url https://example.com --duration 120 --interval 2
```

