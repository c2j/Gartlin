#!/bin/bash

# Test Summary Display After TUI Exit
# This script verifies that the summary is displayed after TUI exits

echo "🧪 Testing Summary Display After TUI Exit"
echo ""
echo "This test will run a short TUI test (15 seconds) and verify that"
echo "the summary is displayed after the test completes."
echo ""
echo "Expected behavior:"
echo "1. ✅ TUI interface displays for 15 seconds"
echo "2. ✅ TUI automatically exits when test completes"
echo "3. ✅ Detailed summary is displayed in the terminal"
echo "4. ✅ Summary includes: Total Samples, RPS, Response Time stats, etc."
echo ""
read -p "Press Enter to start the test..."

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
echo "   Watch the TUI interface, it will auto-exit after 15 seconds"
echo "   Then you should see a detailed summary!"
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
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🔍 Verification Checklist:"
echo ""
echo "Did you see the following after TUI exited?"
echo ""
echo "  [ ] ✓ Test Completed!"
echo "  [ ] Summary section with:"
echo "      - Total Samples"
echo "      - Valid Samples"
echo "      - Failed Samples"
echo "      - Success Rate"
echo "      - Duration"
echo "      - RPS"
echo "  [ ] Response Time Statistics:"
echo "      - Mean"
echo "      - Median"
echo "      - P95"
echo "      - P99"
echo "  [ ] Other metrics (TTFB, Load Time, FCP, LCP)"
echo ""
echo "If you saw all of the above, the fix is working! ✅"
echo "If not, there may still be an issue. ❌"
echo ""

