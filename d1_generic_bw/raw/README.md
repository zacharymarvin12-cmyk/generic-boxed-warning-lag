# Raw DailyMed / openFDA / FDA downloads (not shipped)

The lab snapshot of these HTTP bodies is about 219 MB, above the
package size cutoff of about 50 MB. This directory therefore ships:

- `PROBES.tsv` — request log (id, timestamp in America/New_York, method,
  HTTP status, byte length, URL, and POST fields when used).
- `SHA256SUMS` — sha256 of every file in the original `raw/` snapshot
  (582 `.body` files, 3 `.body.404` files, `srlc_bw_2020_2025.txt`, and
  this `PROBES.tsv`).
- This README.

To fetch the bodies into this directory and verify checksums:

    python3 scripts/fetch_raw.py

from the repository root. The script is polite (>= 2 s between requests),
read-only, retries network errors, and exits non-zero on a checksum
mismatch or an unexpected HTTP error. Live bodies embed a per-day stamp
and drift after the 2026-12-07 snapshot: stamp-only drift (exit 3) is
reported separately from content drift (exit 1); see the repository
README, "How to reproduce". It needs a network; the headline-number reproduction in
`scripts/reproduce.sh` does **not**.

These files are U.S. government works (public domain in the United
States). See `NOTICE` at the repository root.

`srlc_bw_2020_2025.txt` is a text extraction of the Safety Labeling
Changes search result, produced from `srlc_bw_2020_2025.body` during
the original run; the fetch script does not recreate it. The derived
table `../srlc_rows.tsv` is shipped and is enough for offline
reproduction of the published numbers.
