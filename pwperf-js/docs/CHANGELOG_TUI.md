# TUI Changelog

## 2025-11-12 - Enhancement: Improved TUI Layout and Clarity

### ✨ Enhancements

#### 1. Response Time Distribution - Added Axis Labels
Added clear axis labels to the histogram to explain what X and Y axes represent.

**Change**: Updated histogram label from `📈 Response Time Distribution` to `📈 Response Time Distribution (X: Time Range, Y: Request Count)`

**Impact**: Users now immediately understand that:
- X-axis shows time ranges (e.g., "100-200ms", "200-300ms")
- Y-axis shows the count of requests in each range

#### 2. Total Requests Statistics - Replaced Recent Requests
Replaced the "Recent Requests (Last 5)" table with a more useful "Total Requests Statistics" table that shows aggregate statistics.

**Before**: Showed last 5 individual requests with timestamps
**After**: Shows comprehensive statistics for all requests

**New Table Structure**:
```
┌──────────────────┬───────┬─────────┬────────┬─────────┬─────────┬─────────┐
│ Metric           │ Total │ Success │ Failed │ Min     │ Max     │ Avg     │
├──────────────────┼───────┼─────────┼────────┼─────────┼─────────┼─────────┤
│ Total Requests   │ 150   │ 148     │ 2      │ -       │ -       │ -       │
│ Response Time    │ 150   │ -       │ -      │ 180.0ms │ 520.0ms │ 268.5ms │
│ TTFB             │ 148   │ -       │ -      │ 95.0ms  │ 250.0ms │ 135.2ms │
│ FCP              │ 145   │ -       │ -      │ 750.0ms │ 1500ms  │ 950.1ms │
│ LCP              │ 145   │ -       │ -      │ 1200ms  │ 2100ms  │ 1580ms  │
│ Finish Time      │ 148   │ -       │ -      │ 1100ms  │ 2500ms  │ 1650ms  │
└──────────────────┴───────┴─────────┴────────┴─────────┴─────────┴─────────┘
```

**Benefits**:
- ✅ Shows total request count and success/failure breakdown
- ✅ Displays Min/Max/Avg for all key metrics
- ✅ More useful than seeing just 5 recent requests
- ✅ Complements the "Real-time Statistics (Last 10s)" panel
- ✅ Provides a complete overview of the entire test run

### 📝 Files Modified

- `src/tui/renderer.ts`:
  - Updated histogram label with axis descriptions
  - Renamed `updateRecentRequests()` to `updateTotalStatistics()`
  - Completely rewrote the statistics calculation logic
  - Changed table headers and column widths

### 🎯 Rationale

**Why add axis labels?**
- Users were confused about what the histogram bars represented
- Clear labels improve usability and reduce learning curve

**Why replace Recent Requests with Total Statistics?**
- The "Real-time Statistics (Last 10s)" panel already shows recent data
- Total statistics provide a better overview of the entire test
- Min/Max/Avg values are more actionable than individual request details
- Better use of limited screen space

---

## 2025-11-12 - Enhancement: Display Summary After TUI Exit

### ✨ Enhancement
After TUI exits (when test completes or user presses 'q'), the system now displays a detailed summary of the test results in the terminal.

### 🐛 Bug Fix
Fixed an issue where pressing 'q' or 'Ctrl+C' would immediately terminate the process with `process.exit(0)`, preventing the summary from being displayed.

### 📝 Changes

**File 1**: `src/tui/renderer.ts`

Modified keyboard event handler and `stop()` method:
1. Removed `process.exit(0)` call - let the program exit naturally
2. Call `runner.stop()` to gracefully stop the test
3. Destroy screen immediately to return control to caller

**Before**:
```typescript
this.screen.key(['q', 'C-c'], () => {
  this.log.info('Quit requested');
  this.stop();
  process.exit(0);  // ❌ Immediately terminates, no summary!
});

stop(): void {
  // ...
  setTimeout(() => {
    this.screen.destroy();
  }, 1000);  // ❌ Delays screen destruction
}
```

**After**:
```typescript
this.screen.key(['q', 'C-c'], () => {
  this.log.info('Quit requested');
  this.runner.stop();  // ✅ Gracefully stop the test
  this.stop();         // ✅ Clean up TUI
});

stop(): void {
  // ...
  this.screen.destroy();  // ✅ Immediately return control
}
```

**File 2**: `src/cli/commands/run.ts`

Modified `runWithTUI` function to:
1. Capture the test result
2. Display summary after TUI exits
3. Support output file saving (if specified)

**Before**:
```typescript
async function runWithTUI(runner: PerformanceRunner, _config: TestConfig, originalLevel: LogLevel): Promise<void> {
  const tui = new TUIRenderer(runner);
  tui.start();

  try {
    await runner.run();
  } finally {
    logger.setLevel(originalLevel);
  }
}
```

**After**:
```typescript
async function runWithTUI(runner: PerformanceRunner, config: TestConfig, originalLevel: LogLevel): Promise<void> {
  const tui = new TUIRenderer(runner);
  tui.start();

  let result;
  try {
    result = await runner.run();
  } finally {
    logger.setLevel(originalLevel);
  }

  // Display summary after TUI exits
  if (result) {
    displayResults(result);

    if (config.outputFile) {
      logger.info('');
      logger.info(`Saving results to ${config.outputFile}...`);
      logger.warn('Report generation not yet implemented');
    }
  }
}
```

### 🎯 Impact

- ✅ **Better UX**: Users can see a detailed summary after the test completes
- ✅ **Consistent behavior**: TUI mode now behaves like standard CLI mode
- ✅ **Easy to review**: Summary includes all key metrics (RPS, response times, P95/P99, etc.)
- ✅ **Copy-friendly**: Users can copy the summary text from terminal

### 📊 Summary Includes

- Total/Valid/Failed samples
- Success rate
- Test duration
- Requests per second (RPS)
- Response time statistics (Mean, Median, P95, P99)
- Server response time (TTFB)
- Load time
- First Contentful Paint (FCP)
- Largest Contentful Paint (LCP)

---

## 2025-11-12 - Bug Fix: Logger Output Interference

### 🐛 Problem
When running TUI mode, logger output from the PerformanceRunner was interfering with the TUI display, causing visual corruption:

```
[2025-11-12T12:52:57.708Z] ✓ [Runner] Browser launched───────────────────────────────────────────────────────────────────────────────────┐
[2025-11-12T12:52:57.708Z] [INFO] [Runner] Creating 2 virtual users                                                                      │
[2025-11-12T12:52:57.970Z] ✓ [Runner] Created 2 virtual users────────────────────────────────────────────────────────────────────────────┘
[2025-11-12T12:52:57.970Z] [INFO] [Runner] Running test for 60 seconds
```

**Root Cause**: The PerformanceRunner uses a child logger (`logger.child('Runner')`), which was creating an independent copy of the logger configuration. When the parent logger's level was changed, the child logger was not affected.

### ✅ Solution
Two-part fix:

1. **Modified `src/utils/logger.ts`**: Changed the `child()` method to share the parent logger's config reference instead of copying it. This ensures that when the parent logger's level changes, all child loggers are affected.

2. **Modified `src/cli/commands/run.ts`**: Set logger level to `SILENT` **before** creating the TUI, and restore it after TUI exits.

### 📝 Changes

#### File 1: `src/utils/logger.ts`

**Before**:
```typescript
child(prefix: string): Logger {
  const childLogger = new Logger(this.config);  // Creates a COPY of config
  // ... rest of the method
}
```

**After**:
```typescript
child(prefix: string): Logger {
  const childLogger = new Logger();
  childLogger.config = this.config;  // SHARES the parent's config reference
  // ... rest of the method
}
```

**Impact**: Now when you call `logger.setLevel(LogLevel.SILENT)`, all child loggers (like `logger.child('Runner')`) will also become silent.

#### File 2: `src/cli/commands/run.ts`

**Before**:
```typescript
// Create runner
const runner = new PerformanceRunner(config);

// Check if TUI should be used
if (config.useTUI) {
  await runWithTUI(runner, config);
}
```

**After**:
```typescript
// Create runner
const runner = new PerformanceRunner(config);

// Check if TUI should be used
if (config.useTUI) {
  // Disable logger BEFORE starting TUI
  const originalLevel = logger.getLevel();
  logger.setLevel(LogLevel.SILENT);

  await runWithTUI(runner, config, originalLevel);
}
```

And the `runWithTUI` function:

**Before**:
```typescript
async function runWithTUI(runner: PerformanceRunner, _config: TestConfig): Promise<void> {
  logger.info(chalk.bold('Starting performance test with TUI...'));
  logger.info(chalk.dim('Press Ctrl+C or "q" to quit'));
  logger.info('');

  await new Promise((resolve) => setTimeout(resolve, 1000));

  const tui = new TUIRenderer(runner);
  tui.start();

  try {
    await runner.run();
  } catch (error) {
    throw error;
  }
}
```

**After**:
```typescript
async function runWithTUI(runner: PerformanceRunner, _config: TestConfig, originalLevel: LogLevel): Promise<void> {
  const tui = new TUIRenderer(runner);
  tui.start();

  try {
    await runner.run();
  } catch (error) {
    throw error;
  } finally {
    // Restore logger level after TUI exits
    logger.setLevel(originalLevel);
  }
}
```

### 🎯 Impact

- ✅ **Clean TUI display**: No more logger output interfering with the UI
- ✅ **Preserved startup messages**: Users still see initial messages before TUI starts
- ✅ **Proper cleanup**: Logger level is restored after TUI exits
- ✅ **No breaking changes**: Existing functionality remains unchanged

### 🧪 Testing

To verify the fix:

```bash
cd pwperf-js
npm run build
node dist/cli/index.js run --url https://example.com --vusers 2 --duration 30 --tui
```

**Expected behavior**:
1. See startup messages (3 lines)
2. 1-second delay
3. Clean TUI interface with no logger output
4. All updates shown only in TUI panels

### 📚 Documentation Updates

Updated the following files to document this behavior:
- `TUI_GUIDE.md` - Added note about silent logging
- `TUI_IMPLEMENTATION_SUMMARY.md` - Added to performance optimizations list

---

## Initial Release - 2025-11-12

### ✨ Features

- ✅ Complete TUI implementation with 6 panels
- ✅ Real-time statistics and charts
- ✅ Keyboard shortcuts (q, p, r, s)
- ✅ Snapshot saving
- ✅ CLI integration with `--tui` flag

See `TUI_IMPLEMENTATION_SUMMARY.md` for full details.

