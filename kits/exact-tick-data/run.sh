#!/bin/bash
# One command: ./run.sh [small|full]   small: ~1 min on a laptop; full: 2M trades, a few minutes
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip && pip install -q -r requirements.txt
python run.py --size "${1:-small}"
# The same exact sums in plain Raya (public Raya SDK 0.4.0), if installed: checksums must match raya_compare_*
if command -v raya >/dev/null 2>&1 && [ "${1:-small}" = small ]; then raya run tick.ray; fi
