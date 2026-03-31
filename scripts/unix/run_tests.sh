#!/usr/bin/env bash
# scripts/unix/run_tests.sh — SRM Async Playwright Framework
set -euo pipefail

MARKER="${1:-regression}"
BROWSER="${2:-chrome}"
HEADLESS="${3:-false}"

echo "════════════════════════════════════════════════"
echo " SRM Async Playwright Test Runner"
echo " Marker  : $MARKER"
echo " Browser : $BROWSER"
echo " Headless: $HEADLESS"
echo "════════════════════════════════════════════════"

HEADLESS_FLAG=""
[ "$HEADLESS" = "true" ] && HEADLESS_FLAG="--headless"

pipenv run pytest tests/ \
  -m "$MARKER" \
  --brows "$BROWSER" \
  $HEADLESS_FLAG \
  --alluredir=reports/allure-results \
  --reruns 1 --reruns-delay 2 \
  -v -s --tb=short

echo "════════════════════════════════════════════════"
echo " Generating Allure Report..."
echo "════════════════════════════════════════════════"
pipenv run allure generate -c reports/allure-results -o reports/allure-report || true
echo "✅ Report → reports/allure-report/index.html"
