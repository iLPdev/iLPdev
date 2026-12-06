#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

echo "==> [1/4] Checking Python syntax..."
python3 -m py_compile scripts/update_profile.py
python3 -m py_compile tests/test_update_profile.py
echo "✓ Python syntax OK."

echo "==> [2/4] Running automated test suite..."
python3 -m unittest discover -s tests -v
echo "✓ Unit tests passed."

echo "==> [3/4] Testing profile updater execution..."
python3 scripts/update_profile.py
echo "✓ Execution completed."

echo "==> [4/4] Validating generated SVG..."
python3 -c "
import xml.etree.ElementTree as ET
import os

svg_path = 'assets/github-metrics.svg'
assert os.path.exists(svg_path), f'Missing {svg_path}'
tree = ET.parse(svg_path)
root = tree.getroot()
assert root.tag == '{http://www.w3.org/2000/svg}svg', 'Invalid root tag'
print('✓ Valid SVG XML generated at ' + svg_path)
"

echo "==> All verification gates passed successfully!"
