#!/usr/bin/env python3
"""Fetch the original DailyMed / openFDA / FDA raw bodies and verify SHA-256.

Usage (from the repository root):

    python3 scripts/fetch_raw.py

Polite and read-only: >= 2 s between requests, no logins, no click-through.
Exits 0 only if every checksum in d1_generic_bw/raw/SHA256SUMS matches
(except srlc_bw_2020_2025.txt, which is a derived extraction and is not
re-fetched; it is already present in the original snapshot only).
This script needs a network. Headline-number reproduction does not.
"""
from __future__ import annotations

import hashlib
import json
import os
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


def get(url, data=None, timeout=60):
    body = None
    if data:
        # data is a JSON object string as logged in PROBES.tsv
        obj = json.loads(data) if data and data not in ("", "null") else None
        if obj:
            body = urllib.parse.urlencode(obj, doseq=True).encode()
    req = urllib.request.Request(url, data=body, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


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
    mismatches = []
    # Always verify PROBES.tsv itself (shipped).
    expected = sums.get("PROBES.tsv")
    if expected:
        got = sha256(PROBES)
        if got != expected:
            mismatches.append(("PROBES.tsv", expected, got))
        else:
            ok += 1
    for name, digest in sums.items():
        if name == "PROBES.tsv":
            continue
        dest = RAW / name
        if name == "srlc_bw_2020_2025.txt":
            if dest.is_file():
                got = sha256(dest)
                if got != digest:
                    mismatches.append((name, digest, got))
                else:
                    ok += 1
            else:
                skipped_txt += 1
                print(f"SKIP {name}: derived extraction, not re-fetched (see raw/README.md)")
            continue
        # .body.404 or .body
        if dest.is_file():
            got = sha256(dest)
            if got != digest:
                mismatches.append((name, digest, got))
            else:
                ok += 1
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
        code, body = get(pr["url"], pr["data"] if pr["method"] == "POST" else None)
        last = time.time()
        if allow404:
            if code != 404:
                print(f"{rid}: expected HTTP 404, got {code}", file=sys.stderr)
                missing += 1
                continue
            dest.write_bytes(body)
        else:
            if code != 200:
                print(f"{rid}: HTTP {code} {pr['url']}", file=sys.stderr)
                missing += 1
                continue
            dest.write_bytes(body)
        got = sha256(dest)
        if got != digest:
            mismatches.append((name, digest, got))
        else:
            ok += 1
            print(f"OK {name}")
    print(f"verified={ok} skipped={skipped_txt} missing={missing} mismatches={len(mismatches)}")
    for name, exp, got in mismatches:
        print(f"MISMATCH {name} expected {exp} got {got}", file=sys.stderr)
    return 1 if mismatches or missing else 0


if __name__ == "__main__":
    sys.exit(main())
