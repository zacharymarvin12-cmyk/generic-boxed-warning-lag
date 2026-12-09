#!/bin/bash
# Offline reproduction of the published D1 headline numbers.
# From the repository root:
#   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # once (Debian/Ubuntu refuse a system-wide pip install, PEP 668)
#   ./scripts/reproduce.sh
# The script uses .venv/bin/python when the venv exists, otherwise python3 from PATH (which then needs numpy and pytest).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python
exec "$PY" scripts/reproduce.py "$@"
