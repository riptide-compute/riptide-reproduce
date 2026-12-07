#!/bin/bash
# One command: ./run.sh   (under a minute on a laptop). Needs Python 3.10-3.13 (SciPy 1.16 wheels).
set -euo pipefail
cd "$(dirname "$0")"
PY=$(command -v python3.13 || command -v python3.12 || command -v python3.11 || command -v python3.10 || command -v python3)
"$PY" -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip && pip install -q scipy==1.16.3 mpmath==1.3.0
python run.py
