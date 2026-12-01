#!/bin/bash
# One command: ./run.sh [small|full]   small (n=1024): a minute on a laptop or a free Colab GPU; full (n=8192): a cloud GPU
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip && pip install -q numpy==2.3.5
if command -v nvidia-smi >/dev/null 2>&1; then pip install -q torch==2.9.1; else pip install -q torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu; fi
python run.py --size "${1:-small}"
