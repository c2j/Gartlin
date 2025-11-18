#!/bin/bash

# Test script for resource details export functionality

echo "======================================================================"
echo "Testing Resource Details Export Functionality"
echo "======================================================================"
echo ""

# Test 1: Basic resource export (JSON)
echo "Test 1: Basic resource export with JSON format"
echo "----------------------------------------------------------------------"
node dist/cli/index.js run \
  --url http://localhost:8002/AM/1/1 \
  --vusers 1 \
  --duration 10 \
  --interval 2 \
  --export-resources \
  --output test-resources.json \
  --format json

echo ""
echo "Checking generated files..."
if [ -f "test-resources-resources.json" ]; then
  echo "✅ JSON file created: test-resources-resources.json"
  echo "   File size: $(du -h test-resources-resources.json | cut -f1)"
  echo "   Sample count: $(grep -o '"sampleId"' test-resources-resources.json | wc -l)"
else
  echo "❌ JSON file not found"
fi

if [ -f "test-resources-page-metrics.csv" ]; then
  echo "✅ Page metrics CSV created: test-resources-page-metrics.csv"
  echo "   File size: $(du -h test-resources-page-metrics.csv | cut -f1)"
  echo "   Row count: $(wc -l < test-resources-page-metrics.csv)"
else
  echo "❌ Page metrics CSV not found"
fi

if [ -f "test-resources-resource-details.csv" ]; then
  echo "✅ Resource details CSV created: test-resources-resource-details.csv"
  echo "   File size: $(du -h test-resources-resource-details.csv | cut -f1)"
  echo "   Row count: $(wc -l < test-resources-resource-details.csv)"
else
  echo "❌ Resource details CSV not found"
fi

echo ""
echo "======================================================================"
echo "Test 2: Resource export with sampling rate"
echo "----------------------------------------------------------------------"
node dist/cli/index.js run \
  --url http://localhost:8002/AM/1/1 \
  --vusers 1 \
  --duration 10 \
  --interval 2 \
  --export-resources \
  --resource-sampling-rate 2 \
  --output test-resources-sampled.json

echo ""
echo "======================================================================"
echo "Test 3: Resource export with type filter (only scripts and css)"
echo "----------------------------------------------------------------------"
node dist/cli/index.js run \
  --url http://localhost:8002/AM/1/1 \
  --vusers 1 \
  --duration 10 \
  --interval 2 \
  --export-resources \
  --resource-types "script,css" \
  --output test-resources-filtered.json

echo ""
echo "======================================================================"
echo "Test completed!"
echo "======================================================================"
echo ""
echo "Generated files:"
ls -lh test-resources*.json test-resources*.csv 2>/dev/null || echo "No files generated"
echo ""
echo "To view JSON data:"
echo "  cat test-resources-resources.json | jq '.summary'"
echo ""
echo "To view CSV data:"
echo "  head -20 test-resources-resource-details.csv"
echo ""
echo "To clean up:"
echo "  rm test-resources*.json test-resources*.csv"

