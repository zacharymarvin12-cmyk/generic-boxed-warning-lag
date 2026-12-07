# Manifest — generic-boxed-warning-lag (local release candidate)

Package root: this directory.
Intended public home (not pushed from this copy):
https://github.com/zacharymarvin12-cmyk/generic-boxed-warning-lag

Author and copyright: Zachary Marvin, 2026.
Licences: MIT (code, `LICENSE`); CC BY 4.0 (paper, `LICENSE-paper`).
See `NOTICE` for third-party terms. Public FDA/NLM data are public domain
in the United States.

- File inventory and checksums: `SHA256SUMS` (every shipped file except
  `SHA256SUMS` itself).
- Public paper: `paper/PAPER.pdf` (8 pages; sha256 `219059d475f1f78d126d427838da22bc44cf302bd785f6dbe9b8e6b863e823e0`).
- Paper source: `paper/PAPER.md` (sha256 `f1f7f25fb27df996e3d81b1bf0e2c66a77239e6aaf1bf5b51b66d6cf21dbbe51`).
- `SOURCE_DATE_EPOCH=1796662800`. Two offline rebuilds of the shipped
  sources were byte-identical.
- Frozen decision rule: `d1_generic_bw/decide.py` (sha256 prefix `e1d77125`).
- Critic clearance: `scouting/CR_D1P2_20261207.md` (sha256 prefix `22eeb11c`).
- Headline reproduction (offline): `./scripts/reproduce.sh`.

The laboratory source tree under the original project directory was not
modified. Derived data files in this package are byte-identical to that
tree. A few scripts have relative-path rewrites only (`scripts/PATH_REWRITES.md`).
Raw DailyMed/openFDA/FDA HTTP bodies are not shipped (about 219 MB); see
`d1_generic_bw/raw/README.md`.
