#!/usr/bin/env python3
"""Fetch the original DailyMed / openFDA / FDA raw bodies and verify SHA-256.

Usage (from the repository root):

    python3 scripts/fetch_raw.py

Polite and read-only: >= 2 s between requests, no logins, no click-through.
This script needs a network. Headline-number reproduction does not.

Live bodies drift after the snapshot date (7 December 2026). Many bodies embed a
per-day stamp (DailyMed `metadata.db_published_date`, openFDA `meta.last_updated`),
so a byte-exact sha256 stops matching even when the content is unchanged. The
script therefore reports two kinds of difference separately, each printed as it
happens:

  MISMATCH-STAMP    the pinned sha256 is reproduced exactly once the volatile stamp
                    is reset to a snapshot-era value (only the stamp differs)
  MISMATCH-CONTENT  anything else (real upstream change, or a stamp we cannot reset)

Network errors (URL errors, timeouts, SSL errors, HTTP 429/5xx) are retried with
backoff (5 s, 15 s, 45 s). A file that still fails is reported as ERROR and the
run continues. Bodies already in raw/ are re-verified, not re-downloaded, so an
interrupted run can simply be started again.

Exit code: 0 every checksum matches; 3 only stamp-only drift (no content drift,
no errors); 1 content drift, missing or unfetchable files; 2 missing input files.
"""
from __future__ import annotations

import datetime
import hashlib
import http.client
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "d1_generic_bw" / "raw"
SUMS = RAW / "SHA256SUMS"
PROBES = RAW / "PROBES.tsv"
UA = "generic-boxed-warning-lag/0.1 (research; +https://github.com/zacharymarvin12-cmyk/generic-boxed-warning-lag)"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_sums():
    out = {}
    for line in SUMS.read_text().splitlines():
        if not line.strip():
            continue
        digest, path = line.split(None, 1)
        name = Path(path).name
        out[name] = digest
    return out


def load_probes():
    """Last probe row wins for each rid."""
    rows = {}
    for line in PROBES.read_text().splitlines():
        if not line.strip():
            continue
        c = line.rstrip("\n").split("\t")
        rid, ts, method, code, length, url = c[0], c[1], c[2], c[3], c[4], c[5]
        data = c[6] if len(c) > 6 else ""
        rows[rid] = {
            "method": method,
            "code": int(code) if code.isdigit() else code,
            "url": url,
            "data": data,
        }
    return rows


RETRY_SLEEPS = (5, 15, 45)  # seconds before retry 1, 2, 3
NETWORK_ERRORS = (urllib.error.URLError, socket.timeout, TimeoutError, ssl.SSLError, ConnectionError, http.client.HTTPException)


def get(url, data=None, timeout=60, _urlopen=None, _sleep=None):
    """GET/POST with retry. Returns (status, body). Raises only after all retries failed."""
    urlopen = _urlopen or urllib.request.urlopen
    sleep = _sleep or time.sleep
    body = None
    if data:
        # data is a JSON object string as logged in PROBES.tsv
        obj = json.loads(data) if data and data not in ("", "null") else None
        if obj:
            body = urllib.parse.urlencode(obj, doseq=True).encode()
    last_err = None
    for attempt in range(len(RETRY_SLEEPS) + 1):
        req = urllib.request.Request(url, data=body, headers={"User-Agent": UA})
        try:
            with urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < len(RETRY_SLEEPS):
                last_err = e
            else:
                return e.code, e.read()
        except NETWORK_ERRORS as e:
            last_err = e
        if attempt < len(RETRY_SLEEPS):
            print(f"RETRY {attempt + 1}/{len(RETRY_SLEEPS)} after {last_err!r}: {url[:90]}", file=sys.stderr, flush=True)
            sleep(RETRY_SLEEPS[attempt])
    raise last_err


# Volatile per-day stamps embedded in the bodies (see module docstring).
SNAPSHOT_DB_PUBLISHED_DATE = "Dec 04, 2026 10:53:28PM EST"  # DailyMed history bodies in the 2026-12-07 snapshot
LAST_UPDATED_FIRST_DAY = datetime.date(2026, 11, 20)  # openFDA meta.last_updated candidates: snapshot-era window
LAST_UPDATED_LAST_DAY = datetime.date(2026, 12, 8)
_DB_RE = re.compile(rb'"db_published_date": "([^"]+)"')
_LU_RE = re.compile(rb'"last_updated": "(\d{4}-\d\d-\d\d)"')


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def classify(body: bytes, expected: str) -> str:
    """'OK' (sha matches), 'STAMP' (matches after resetting the volatile stamp) or 'CONTENT'."""
    if sha256_bytes(body) == expected:
        return "OK"
    m = _DB_RE.search(body)
    if m and sha256_bytes(body.replace(m.group(1), SNAPSHOT_DB_PUBLISHED_DATE.encode())) == expected:
        return "STAMP"
    m = _LU_RE.search(body)
    if m:
        day = LAST_UPDATED_LAST_DAY
        while day >= LAST_UPDATED_FIRST_DAY:
            cand = b'"last_updated": "%s"' % day.isoformat().encode()
            if sha256_bytes(body.replace(m.group(0), cand)) == expected:
                return "STAMP"
            day -= datetime.timedelta(days=1)
    return "CONTENT"


def main() -> int:
    if not SUMS.is_file() or not PROBES.is_file():
        print("fetch_raw.py: missing raw/SHA256SUMS or raw/PROBES.tsv", file=sys.stderr)
        return 2
    sums = load_sums()
    probes = load_probes()
    RAW.mkdir(parents=True, exist_ok=True)
    last = 0.0
    ok = 0
    skipped_txt = 0
    missing = 0
    errors = 0
    stamp_drift = []
    content_drift = []

    def record(name, body, digest):
        """Count one verified-or-drifted body and print drift immediately."""
        nonlocal ok
        kind = classify(body, digest)
        if kind == "OK":
            ok += 1
            print(f"OK {name}", flush=True)
        elif kind == "STAMP":
            stamp_drift.append(name)
            print(f"MISMATCH-STAMP {name} (only the volatile day stamp differs)", flush=True)
        else:
            content_drift.append(name)
            print(f"MISMATCH-CONTENT {name} expected {digest} got {sha256_bytes(body)}", flush=True)

    # Always verify PROBES.tsv itself (shipped).
    expected = sums.get("PROBES.tsv")
    if expected:
        record("PROBES.tsv", PROBES.read_bytes(), expected)
    for name, digest in sums.items():
        if name == "PROBES.tsv":
            continue
        dest = RAW / name
        if name == "srlc_bw_2020_2025.txt":
            if dest.is_file():
                record(name, dest.read_bytes(), digest)
            else:
                skipped_txt += 1
                print(f"SKIP {name}: derived extraction, not re-fetched (see raw/README.md)")
            continue
        # .body.404 or .body
        if dest.is_file():
            record(name, dest.read_bytes(), digest)
            continue
        # Need to fetch
        if name.endswith(".body.404"):
            rid = name[: -len(".body.404")]
            allow404 = True
            dest = RAW / (rid + ".body.404")
        elif name.endswith(".body"):
            rid = name[: -len(".body")]
            allow404 = False
            dest = RAW / name
        else:
            print(f"SKIP unknown snapshot file {name}")
            skipped_txt += 1
            continue
        if rid not in probes:
            print(f"NO PROBE for {name}", file=sys.stderr)
            missing += 1
            continue
        pr = probes[rid]
        wait = 2.05 - (time.time() - last)
        if wait > 0:
            time.sleep(wait)
        try:
            code, body = get(pr["url"], pr["data"] if pr["method"] == "POST" else None)
        except NETWORK_ERRORS as e:
            last = time.time()
            print(f"ERROR {rid}: {e!r} after {len(RETRY_SLEEPS)} retries (rerun to resume)", file=sys.stderr, flush=True)
            errors += 1
            continue
        last = time.time()
        if allow404:
            if code != 404:
                print(f"{rid}: expected HTTP 404, got {code}", file=sys.stderr)
                missing += 1
                continue
        else:
            if code != 200:
                print(f"{rid}: HTTP {code} {pr['url']}", file=sys.stderr)
                missing += 1
                continue
        dest.write_bytes(body)
        record(name, body, digest)
    print(f"verified={ok} stamp_only_drift={len(stamp_drift)} content_drift={len(content_drift)} "
          f"skipped={skipped_txt} missing={missing} errors={errors}")
    if content_drift or missing or errors:
        return 1
    return 3 if stamp_drift else 0


if __name__ == "__main__":
    sys.exit(main())
