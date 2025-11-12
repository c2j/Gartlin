#!/bin/bash

# Test TUI functionality
# This script runs a quick performance test with TUI enabled

echo "Testing pwperf TUI functionality..."
echo ""

# Build the project first
echo "Building project..."
npm run build

echo ""
echo "Running performance test with TUI..."
echo "Press 'q' or Ctrl+C to quit"
echo ""

# Run a short test with TUI
node dist/cli/index.js run \
  --url "https://example.com" \
  --vusers 2 \
  --duration 30 \
  --interval 2 \
  --tui \
  --headless

echo ""
echo "Test completed!"

