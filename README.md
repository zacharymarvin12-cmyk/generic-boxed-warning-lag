# Superseded or Missing Boxed Warning Text on U.S. Generic Drug Labels after Brand Safety Labeling Changes, 2020–2025

Working paper, 7 December 2026 (America/New_York).

Public release. Copyright and authorship: Zachary Marvin. The public repository is [https://github.com/zacharymarvin12-cmyk/generic-boxed-warning-lag](https://github.com/zacharymarvin12-cmyk/generic-boxed-warning-lag).

**This is not medical advice, not regulatory advice, and not a policy recommendation.** The study measures whether generic Structured Product Label text matches the corresponding brand boxed warning after a dated change. It does not study dispensing, prescribing, or patient outcomes, and it does not demonstrate patient harm.

## Licences

- **Code** (analysis scripts, tests, and reproduction runners): MIT. See `LICENSE`.
- **Paper text and figures** (`paper/PAPER.md`, `paper/PAPER.tex`, `paper/PAPER.pdf`, `paper/CITATIONS.md`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See `LICENSE-paper`.
- **Copyright holder and author:** Zachary Marvin.
- **Public FDA and NLM data** (openFDA, DailyMed, Drugs@FDA Safety Labeling Changes): U.S. government works, public domain in the United States. See `NOTICE`.
- **`paper/ieee.csl`:** CC BY-SA 3.0 (Citation Style Language / IEEE style). See `NOTICE`.

## What is in this package

| Path | Role |
|---|---|
| `paper/PAPER.pdf`, `paper/PAPER.md`, `paper/PAPER.tex` | Public paper (licence-cleaned rebuild of the accepted draft). |
| `paper/CITATIONS.md`, `paper/references.bib` | Citation record and bibliography. |
| `scouting/PREREG_B6_D1_GENERIC_BW_20261206.md` | Pre-registration (sha256 prefix `1ce90091`). |
| `scouting/PREREG_B6_D1_AMENDMENTS.md` and `d1_generic_bw/AMENDMENTS.md` | Amendments A1–A4 and A7 (A7 is the measurement amendment used for the published numbers). |
| `d1_generic_bw/` | Analysis scripts and the derived data needed to reproduce every published number. |
| `d1_generic_bw/decide.py` | Frozen decision rule (sha256 prefix `e1d77125`). |
| `d1_generic_bw/ADJUDICATION_d1b.tsv`, `result_d1b.json`, `spl_rows_d1b.tsv` | First-coder adjudication and the A7 pair table. |
| `d1_generic_bw/blind_f1/` | Blind second-coder input, rulings, agreement, and Critic resolution (including `resolve_f1_d1p.py` and the G018 boxed-warning image). |
| `scouting/CR_D1P2_20261207.md` | Critic clearance (READY-FOR-USER), with the supporting reviews listed in the paper. |
| `_lib/icc.py`, `_lib/stats.py` | Shared ICC, Kish *n*_eff, and Wilson lower-bound helpers. |
| `scripts/reproduce.sh` | Offline reproduction of the headline numbers. |
| `d1_generic_bw/raw/` | SHA-256 list and request log for the original FDA/NLM downloads, plus `scripts/fetch_raw.py`. The bodies themselves are not shipped (about 219 MB). |
| `archive/` | Superseded pre-A7 records and scratch viewers, labelled as such. |
| `NOTICE` | Third-party attributions and terms. |

## Headline result

The abstract of the paper uses this sentence verbatim:

> Hand review of generic labels for 29 FDA Boxed Warning changes (2020-2025) found that 43 of 246 generic labeler-by-drug pairs (17%; 95% lower bound 12%, or 9% counting each warning change once) still showed superseded or missing Boxed Warning text at least 180 days later, 24 of them in three drugs; 13 of the 43 keep the same safety message in older wording. A blind second coder agreed on 38 of 46 label groups (kappa 0.67), and the lower bound stays above 5% under either coder's rulings. This is non-conformance with the brand label, not demonstrated patient harm.

Registered one-decimal figures after Critic resolution of the blind coding, with prior-sample carry-over on, are **43/246**, labeler-clustered 95% lower bound **12.3%**, event-clustered lower bound **9.4%**, and benzodiazepine-class-collapsed event lower bound **8.1%**. Group-level Cohen's kappa is **0.665** (raw agreement 38/46). The decision call is GO on the pre-registered rule (Wilson lower bound at labeler Kish *n*_eff at or above 5%). An unregistered rescoring that counts only labels missing safety content, rather than superseded wording, is **30/246** with an event-clustered lower bound of **4.8%**; the paper labels that figure UNREGISTERED and discloses it.

## How to reproduce

Python 3.10+ with `numpy` and `pytest` is enough for the numbers (tested with CPython 3.13.5, numpy 2.5.5, pytest 9.2.0, which `requirements.txt` pins). The reproduction itself needs no network; installing the two packages does. Install them into a virtual environment: a system-wide `pip install` is refused on current Debian/Ubuntu (PEP 668, `externally-managed-environment`).

```bash
# From the repository root.
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./scripts/reproduce.sh      # uses .venv/bin/python when .venv exists
```

That command runs the unit tests, replays `analyze_d1b.py` against the shipped tables (first-coder 42/246, matching `result_d1b.json`), replays `blind_f1/critic_resolution/resolve_f1_d1p.py` (resolved 43/246; labeler LB 12.3%; event LB 9.4%; benzo-collapsed 8.1%; kappa 0.665), and runs `paper/check_numbers.py` (every numeric token in `PAPER.md` mapped, 0 misses). Equivalent explicit commands:

```bash
.venv/bin/python -m pytest -q d1_generic_bw/tests _lib/test_icc.py _lib/test_stats.py
.venv/bin/python scripts/reproduce.py
cd paper && ../.venv/bin/python check_numbers.py
```

To rebuild the PDF (optional; needs pandoc 3.14, tectonic 0.17, and the DejaVu fonts). pandoc 3.14 is not in most distributions: download the `pandoc-3.14-linux-amd64.tar.gz` release from https://github.com/jgm/pandoc/releases/tag/3.14 (sha256 `c5f4720cdefb3f7bdc5d07202ef579feef0d1370773c873804dd8fdaa8c4f1b8`), unpack it and put `pandoc-3.14/bin` on `PATH`; tectonic 0.17.0 must also be on `PATH` (its first run downloads TeX support files). With those tools the PDF rebuilds byte for byte (sha256 `219059d475f1f78d126d427838da22bc44cf302bd785f6dbe9b8e6b863e823e0`). Without pandoc, `build.sh` stops with an error message. `D1_OFFLINE_KIT=/path` can point at a local offline kit; there is no implicit default location.

```bash
cd paper && ./build.sh
# SOURCE_DATE_EPOCH=1796662800 is fixed in build.sh so two builds of the
# same sources are byte-identical.
```

To download the original FDA/NLM HTTP bodies and verify checksums (optional; needs a network; about 219 MB; about 25 minutes at the polite 2 s per request):

```bash
python3 scripts/fetch_raw.py
```

**Expect drift after the snapshot date (7 December 2026).** These are live API responses. Many bodies embed a per-day stamp (DailyMed `metadata.db_published_date`, openFDA `meta.last_updated`), so their sha256 stops matching even when nothing else changed; other bodies change for real as FDA updates labels. On 9 December 2026, two days after the snapshot, 320 of 587 matched and 266 differed: 201 differed only by that stamp, and 65 differed in ways the stamp does not explain (openFDA NDC, label and drug-label queries, and two Safety Labeling Change pages; most likely real upstream updates). The script reports the two kinds separately, printing `MISMATCH-STAMP` or `MISMATCH-CONTENT` for each file as it goes, retries network errors (URL, timeout, SSL, HTTP 429/5xx) and continues after a file that still fails. Exit code 0 means every checksum matched, 3 means only stamp drift, 1 means content drift or missing/unfetchable files. The published numbers do not depend on this download: they reproduce offline from the shipped derived tables.

A few analysis scripts in this package differ from the frozen laboratory copies only by relative-path rewrites, so the package runs outside the original directory layout. `decide.py` and the derived data files are byte-identical. See `scripts/PATH_REWRITES.md`.

## Data provenance

The study frame is FDA Boxed Warning Safety Labeling Changes with approval dates from 2020-01-01 through 2025-06-30. Current ANDA labels were taken from the openFDA drug-label endpoint and DailyMed, with dosage-form matching from the openFDA NDC directory. The snapshot used for the published numbers was fetched on 7 December 2026 (America/New_York), with a polite delay of at least two seconds between requests and no logins. Request identifiers, URLs, and timestamps are in `d1_generic_bw/raw/PROBES.tsv`; checksums of the original bodies are in `d1_generic_bw/raw/SHA256SUMS`.

Those bodies are U.S. government works and are public domain in the United States (see `NOTICE`). They are not shipped here only because of size. The derived tables in `d1_generic_bw/` (including `spl_rows_d1b.tsv`, `ADJUDICATION_d1b.tsv`, `pairs_d1b.tsv`, `walk_log.tsv`, and the blind-coding files) are sufficient to reproduce every published number offline.

## Limitations

This is a research screen of label text, not a study of patient harm. The 17% / 12% magnitude is sensitive to how superseded wording is scored and is concentrated in a few drugs: after resolution, 13 of the 43 G pairs still carry the same safety message in older wording, and 24 of the 43 are in three drugs (hydroxyurea, venlafaxine, and clonazepam). On the unregistered missing-safety-content estimand, the event-clustered lower bound is 4.8%. Generalisation to all 2020–2025 Boxed Warning changes is limited by the frame (35 of 64 walked drugs were replaced; 29 events were retained). Dosage-form data come from the openFDA NDC directory. Full limitations are in the paper.

## Citation

> Zachary Marvin (2026). Superseded or Missing Boxed Warning Text on U.S. Generic Drug Labels after Brand Safety Labeling Changes, 2020–2025. Working paper. https://github.com/zacharymarvin12-cmyk/generic-boxed-warning-lag

A machine-readable record is in `CITATION.cff`. After a public release, a version tag or preprint identifier can be added to the citation.

Data citation: U.S. Food and Drug Administration and U.S. National Library of Medicine, public labeling resources (openFDA, DailyMed, and Drugs@FDA Safety Labeling Changes), snapshot of 7 December 2026.
