#!/bin/bash
# Offline reproduction of the published D1 headline numbers.
# From the repository root: ./scripts/reproduce.sh
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 scripts/reproduce.py "$@"
