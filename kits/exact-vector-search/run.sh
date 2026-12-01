#!/bin/bash
# One command: ./run.sh [small|full]   (small: ~1 min on a laptop CPU; full: a few minutes, GPU recommended)
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
# stock PyTorch for the comparison: CPU wheel unless a CUDA GPU is present
if command -v nvidia-smi >/dev/null 2>&1; then pip install -q torch; else pip install -q torch --index-url https://download.pytorch.org/whl/cpu; fi
python run.py --size "${1:-small}"
