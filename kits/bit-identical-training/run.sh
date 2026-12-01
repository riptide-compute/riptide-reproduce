#!/bin/bash
# One command: ./run.sh   (~1 min on a laptop CPU). Prints the hash with all threads and with 1 thread,
# and on the GPU if there is one. Compare with EXPECTED.md and with a colleague's machine.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q --upgrade pip && pip install -q numpy==2.3.5
if command -v nvidia-smi >/dev/null 2>&1; then pip install -q torch==2.9.1; else pip install -q torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu; fi
python run.py --device cpu | grep -E 'init_weights_sha|final weights'
python run.py --device cpu --threads 1 | grep -E 'init_weights_sha|final weights'
if command -v nvidia-smi >/dev/null 2>&1; then python run.py --device cuda | grep -E 'init_weights_sha|final weights'; fi
python compare.py
