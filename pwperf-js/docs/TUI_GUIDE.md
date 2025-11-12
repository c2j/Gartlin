# Pwperf TUI (Terminal User Interface) Guide

## 📖 Overview

The TUI mode provides a real-time, interactive terminal interface for monitoring performance tests. It displays live statistics, charts, and request details in a beautiful terminal dashboard.

## 🚀 Quick Start

### Enable TUI Mode

Add the `--tui` flag to your run command:

```bash
pwperf run --url https://example.com --vusers 5 --duration 60 --tui
```

### Example Commands

**Basic TUI test:**
```bash
pwperf run --url https://example.com --tui
```

**Multi-user test with TUI:**
```bash
pwperf run --url https://example.com --vusers 10 --duration 120 --tui
```

**Custom configuration with TUI:**
```bash
pwperf run \
  --url https://example.com \
  --vusers 5 \
  --duration 60 \
  --interval 2 \
  --browser chromium \
  --headless \
  --tui
```

## 🎨 TUI Layout

The TUI interface is divided into 6 sections:

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Header - Test info and progress                             │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ 2. Statistics Table - Real-time metrics (Last 10s)             │
│    - Response Time, TTFB, FCP, LCP, TTI                        │
│    - P50, P90, P95, Mean, Min, Max                             │
└─────────────────────────────────────────────────────────────────┘
┌──────────────────────────┬──────────────────────────────────────┐
│ 3. Response Time         │ 4. Time Series Chart                 │
│    Distribution          │    Requests per Second (Last 60s)    │
│    (Histogram)           │    (Line Chart)                      │
└──────────────────────────┴──────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ 5. Total Requests Statistics - Aggregate metrics for all tests │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ 6. Footer - Keyboard shortcuts                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 1. Header Panel
- **Test URL**: The target URL being tested
- **Virtual Users**: Number of concurrent users
- **Duration**: Total test duration
- **Elapsed**: Time elapsed since test start
- **Remaining**: Time remaining until test completion
- **Progress**: Test progress percentage

### 2. Statistics Table
Shows real-time statistics for the last 10 seconds:
- **Response Time**: Total page load time
- **TTFB**: Time to First Byte (server response time)
- **FCP**: First Contentful Paint
- **LCP**: Largest Contentful Paint
- **TTI**: Time to Interactive

For each metric, displays:
- **P50**: 50th percentile (median)
- **P90**: 90th percentile
- **P95**: 95th percentile
- **Mean**: Average value
- **Min**: Minimum value
- **Max**: Maximum value

### 3. Response Time Distribution
Histogram showing the distribution of response times across different buckets.
- **X-axis**: Time ranges (e.g., "100-200ms", "200-300ms")
- **Y-axis**: Number of requests in each range

### 4. Time Series Chart
Line chart showing requests per second over the last 60 seconds.

### 5. Total Requests Statistics
Shows aggregate statistics for all requests in the test:
- **Total Requests**: Total count, success count, and failed count
- **Response Time**: Min, Max, and Average response times
- **TTFB**: Time to First Byte statistics
- **FCP**: First Contentful Paint statistics
- **LCP**: Largest Contentful Paint statistics
- **Finish Time**: Page finish time statistics

This panel provides a comprehensive overview of the entire test run, complementing the "Real-time Statistics (Last 10s)" panel which shows recent data.

### 6. Footer
Displays available keyboard shortcuts.

## ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` | Quit the test and exit (shows summary) |
| `Ctrl+C` | Quit the test and exit (shows summary) |
| `p` | Pause the display (test continues) |
| `r` | Resume the display |
| `s` | Save snapshot to JSON file |

**Note**: When the test completes or you press `q`/`Ctrl+C`, the TUI will exit and display a detailed summary of the test results in your terminal.

## 📊 Features

### Real-time Updates
- Updates at ~16 FPS (60ms interval) for smooth animations
- Live statistics calculated from the last 10 seconds of data
- Time series chart shows the last 60 seconds

### Post-Test Summary
- After TUI exits, a detailed summary is displayed in the terminal
- Includes all key metrics: RPS, response times, P95/P99, etc.
- Easy to copy and share
- Same format as standard CLI mode

### Snapshot Saving
Press `s` to save a snapshot of current results to a JSON file:
- Filename format: `pwperf-snapshot-YYYY-MM-DDTHH-MM-SS.json`
- Contains: configuration, all results, and summary statistics
- Saved to current working directory

### Pause/Resume
- Press `p` to pause the display (useful for examining current data)
- Test continues running in the background
- Press `r` to resume updates

## 🔧 Technical Details

### Requirements
- Terminal with Unicode support
- TTY (interactive terminal)
- Minimum terminal size: 80x24 characters

### Libraries Used
- **blessed**: Terminal UI framework
- **blessed-contrib**: Charts and widgets
- **simple-statistics**: Statistical calculations

### Performance
- Efficient rendering with smart CSR (Change Set Rendering)
- Minimal CPU usage (~1-2%)
- Memory efficient (stores only necessary data)
- **Silent logging**: Automatically disables console logging to prevent UI interference

## 🐛 Troubleshooting

### TUI not displaying
**Problem**: TUI doesn't start or shows garbled output

**Solutions**:
1. Ensure you're running in an interactive terminal (TTY)
2. Check terminal supports Unicode: `echo $LANG` (should include UTF-8)
3. Try a different terminal emulator (iTerm2, Hyper, Windows Terminal)
4. Increase terminal size to at least 80x24

### Charts not rendering correctly
**Problem**: Charts appear broken or misaligned

**Solutions**:
1. Resize terminal window to be larger
2. Use a terminal with better Unicode support
3. Check font supports box-drawing characters

### TUI exits immediately
**Problem**: TUI starts but exits right away

**Solutions**:
1. Check if test duration is very short
2. Verify URL is accessible
3. Run with `--debug` flag to see error messages

## 📝 Examples

### Example 1: Quick Test
```bash
# 30-second test with 2 users
pwperf run --url https://example.com --vusers 2 --duration 30 --tui
```

### Example 2: Load Test
```bash
# 5-minute load test with 20 users
pwperf run --url https://myapp.com --vusers 20 --duration 300 --tui
```

### Example 3: Mobile Emulation
```bash
# Test with mobile viewport
pwperf run \
  --url https://example.com \
  --viewport 375x667 \
  --user-agent "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)" \
  --tui
```

### Example 4: Firefox Testing
```bash
# Test with Firefox browser
pwperf run --url https://example.com --browser firefox --tui
```

## 🎯 Best Practices

1. **Use TUI for interactive monitoring**: Great for development and debugging
2. **Use standard mode for CI/CD**: Better for automated pipelines
3. **Save snapshots**: Press `s` to capture interesting moments
4. **Monitor in real-time**: Watch for performance degradation patterns
5. **Adjust terminal size**: Larger terminals show more data

## 🔗 Related Documentation

- [Main README](./README.md) - General usage and installation
- [Design Document](../docs/design_v2/03_TUI与Web_Console设计.md) - TUI architecture
- [API Documentation](./docs/API.md) - Programmatic usage

## 💡 Tips

- **Pause for analysis**: Press `p` to freeze the display and examine data
- **Save interesting results**: Press `s` to save snapshots
- **Watch the time series**: Helps identify request rate patterns
- **Monitor P95/P99**: Better indicators than average for user experience
- **Compare real-time vs total**: Real-time stats show recent trends, total stats show overall performance

---

**Happy Testing! 🚀**

