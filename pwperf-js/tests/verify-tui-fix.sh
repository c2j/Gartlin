#!/bin/bash

# Verify TUI Logger Fix
# This script tests that logger output doesn't interfere with TUI display

echo "🔍 Verifying TUI Logger Fix..."
echo ""
echo "This test will:"
echo "1. Build the project"
echo "2. Run a short TUI test (15 seconds)"
echo "3. Verify that no logger output appears during TUI display"
echo ""
echo "Expected behavior:"
echo "✅ You should see 3 startup messages"
echo "✅ Then a clean TUI interface with NO logger output"
echo "✅ All updates should appear only in TUI panels"
echo ""
read -p "Press Enter to continue..."

# Build the project
echo ""
echo "📦 Building project..."
npm run build

if [ $? -ne 0 ]; then
  echo "❌ Build failed!"
  exit 1
fi

echo ""
echo "✅ Build successful!"
echo ""
echo "🚀 Starting TUI test (15 seconds)..."
echo "   Watch for any logger output that shouldn't be there!"
echo ""
sleep 2

# Run TUI test
node dist/cli/index.js run \
  --url "https://example.com" \
  --vusers 2 \
  --duration 15 \
  --interval 2 \
  --tui \
  --headless

echo ""
echo "✅ Test completed!"
echo ""
echo "Did you see any logger output during TUI display?"
echo "If yes, the fix didn't work. If no, the fix is working! ✅"

