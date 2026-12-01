#!/bin/bash
# One command: ./run.sh [small|full]   small: ~1 min on a laptop
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip && pip install -q numpy==2.2.6 scipy==1.16.3 opencv-python-headless==4.12.0.88
python run.py --size "${1:-small}"
