#!/bin/bash
# Build PAPER.pdf from PAPER.md. Free tools only.
# Invoke under nice -n 19; run pandoc and tectonic sequentially, never in parallel.
set -euo pipefail
cd "$(dirname "$0")"
# SOURCE_DATE_EPOCH is fixed on purpose: 1796662800 = 2026-12-07 17:00:00 UTC.
# Tectonic 0.17 takes the PDF CreationDate/ModDate and the trailer /ID from SOURCE_DATE_EPOCH,
# so two builds of the same sources are byte-identical. FORCE_SOURCE_DATE=1 is the TeX Live switch.
export SOURCE_DATE_EPOCH=1796662800
export FORCE_SOURCE_DATE=1

# Prefer tools on PATH. Optionally, set D1_OFFLINE_KIT=/path to a local offline kit (not shipped) holding
# pandoc/pandoc-3.14/bin/pandoc, tectonic-0.17.0/tectonic and tectonic_cache/. There is no implicit default location.
KIT="${D1_OFFLINE_KIT:-}"
if [ -z "${TECTONIC_CACHE_DIR:-}" ] && [ -n "${KIT}" ] && [ -d "$KIT/tectonic_cache" ]; then
  export TECTONIC_CACHE_DIR="$KIT/tectonic_cache"
fi

if command -v pandoc >/dev/null 2>&1; then
  PANDOC="$(command -v pandoc)"
elif [ -n "${KIT}" ] && [ -x "$KIT/pandoc/pandoc-3.14/bin/pandoc" ]; then
  PANDOC="$KIT/pandoc/pandoc-3.14/bin/pandoc"
else
  echo "build.sh: pandoc not found on PATH (need pandoc 3.14: https://github.com/jgm/pandoc/releases/tag/3.14 ; linux-amd64 tarball, put pandoc-3.14/bin on PATH)." >&2
  exit 1
fi
if command -v tectonic >/dev/null 2>&1; then
  TECTONIC="$(command -v tectonic)"
elif [ -n "${KIT}" ] && [ -x "$KIT/tectonic-0.17.0/tectonic" ]; then
  TECTONIC="$KIT/tectonic-0.17.0/tectonic"
elif [ -x "${HOME}/.local/bin/tectonic" ]; then
  TECTONIC="${HOME}/.local/bin/tectonic"
else
  echo "build.sh: tectonic not found on PATH (need tectonic 0.17)." >&2
  exit 1
fi

"$PANDOC" PAPER.md \
  --standalone \
  --from markdown \
  --to latex \
  --output PAPER.tex \
  --number-sections \
  --bibliography=references.bib \
  --citeproc \
  --csl=ieee.csl \
  --variable=geometry:margin=1in \
  --variable=fontsize=11pt \
  --variable=documentclass=article \
  --include-in-header=header-includes.tex \
  --metadata=link-citations:true

python3 postprocess.py
"$TECTONIC" -X compile --keep-logs --keep-intermediates PAPER.tex
echo "Wrote PAPER.pdf"
