#!/bin/bash
# One command: ./run.sh [small|full]   small: 12,000 loans, a few minutes on a laptop; full: 1.2M loans, use a 32+ core box
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip && pip install -q -r requirements.txt
python run.py --size "${1:-small}"
# The same integer-cent schedules in Raya (public Raya SDK 0.4.0), if installed: same totals hash
if command -v raya >/dev/null 2>&1; then python export_loans.py "${1:-small}" && raya run schedule.ray loans.csv; fi
