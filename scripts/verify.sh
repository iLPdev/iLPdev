#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

echo "==> [1/4] Checking Python syntax..."
python3 -m py_compile scripts/update_profile.py
python3 -m py_compile tests/test_update_profile.py
echo "✓ Python syntax OK."

echo "==> [2/4] Running automated test suite..."
TEST_LOG="$(mktemp)"
python3 -m unittest discover -s tests -v 2>&1 | tee "$TEST_LOG"
if grep -qE "skipped=[1-9]" "$TEST_LOG"; then
    echo "ERROR: Test suite silently skipped tests — silent skips are forbidden." >&2
    echo "       Declare test dependencies in requirements-dev.txt, install them, and re-run." >&2
    rm -f "$TEST_LOG"
    exit 1
fi
rm -f "$TEST_LOG"
echo "✓ Unit tests passed."

echo "==> [3/4] Testing profile updater execution..."
python3 scripts/update_profile.py
echo "✓ Execution completed."

echo "==> [4/4] Validating generated SVGs..."
python3 -c "
import xml.etree.ElementTree as ET
import os

for fname in ['assets/metrics-stats.svg', 'assets/metrics-streak.svg']:
    assert os.path.exists(fname), f'Missing {fname}'
    tree = ET.parse(fname)
    root = tree.getroot()
    assert root.tag == '{http://www.w3.org/2000/svg}svg', f'Invalid root tag in {fname}'
    print(f'✓ Valid SVG XML generated at {fname}')
"

echo "==> All verification gates passed successfully!"
