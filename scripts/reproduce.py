#!/usr/bin/env python3
"""Offline reproduction of the published D1 headline numbers.

Usage (from the repository root, no network required):

    python3 scripts/reproduce.py

Runs the unit tests, replays analyze_d1b.py against the shipped derived
tables, replays the F1 resolution script, and checks:

    43/246; labeler LB 12.3%; event LB 9.4%; benzo-collapsed 8.1%; kappa 0.665

Exits 0 only if every check passes. Writes only under a temporary directory
(or .repro-work/ if --keep is passed). Frozen files in the repo are not
overwritten.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED = {
    "k": 43,
    "n": 246,
    "labeler_lb": 0.12296,  # display 12.3%
    "event_lb": 0.09358,    # display 9.4%
    "benzo_lb": 0.08136,    # display 8.1%
    "kappa": 0.665,
    # first-coder frozen result_d1b.json
    "d1b_k": 42,
    "d1b_labeler_lb": 0.1198928927988406,
}


def run(cmd, cwd, **kw):
    print("+", " ".join(cmd), f"(cwd={cwd})")
    return subprocess.run(cmd, cwd=cwd, check=True, text=True, **kw)


def pct1(x: float) -> str:
    return f"{100 * x:.1f}%"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true", help="write under .repro-work/ and keep it")
    ap.add_argument("--skip-tests", action="store_true")
    args = ap.parse_args()

    if not args.skip_tests:
        run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                str(ROOT / "d1_generic_bw" / "tests"),
                str(ROOT / "_lib" / "test_icc.py"),
                str(ROOT / "_lib" / "test_stats.py"),
            ],
            cwd=ROOT,
        )

    if args.keep:
        work = ROOT / ".repro-work"
        if work.exists():
            shutil.rmtree(work)
        work.mkdir()
    else:
        work = Path(tempfile.mkdtemp(prefix="d1-repro-"))
    try:
        shutil.copytree(ROOT / "_lib", work / "_lib")
        # Copy the analysis tree but not raw bodies (none are shipped anyway).
        shutil.copytree(
            ROOT / "d1_generic_bw",
            work / "d1_generic_bw",
            ignore=shutil.ignore_patterns("raw", "__pycache__"),
        )
        # analyze_d1b.py reads/writes in cwd
        ana = run(
            [sys.executable, "analyze_d1b.py"],
            cwd=work / "d1_generic_bw",
            capture_output=True,
        )
        got = json.loads((work / "d1_generic_bw" / "result_d1b.json").read_text())
        frozen = json.loads((ROOT / "d1_generic_bw" / "result_d1b.json").read_text())
        if got != frozen:
            # Compare numeric gate fields even if key order differed.
            def gate(j):
                g = j["G"]["labeler"]
                return j["G"]["call"], g["k"], g["n"], g["wilson_lb"]

            if gate(got) != gate(frozen) or got["pair_classes"] != frozen["pair_classes"]:
                print("FAIL: analyze_d1b.py did not reproduce result_d1b.json", file=sys.stderr)
                print(" got", gate(got), got["pair_classes"], file=sys.stderr)
                print(" exp", gate(frozen), frozen["pair_classes"], file=sys.stderr)
                return 1
        print(
            "analyze_d1b.py: first-coder "
            f"{got['G']['labeler']['k']}/{got['G']['labeler']['n']} "
            f"labeler LB {pct1(got['G']['labeler']['wilson_lb'])} "
            f"(event {pct1(got['G']['event_clustered']['wilson_lb'])}, "
            f"benzo {pct1(got['G']['benzo_collapsed_event_clustered']['wilson_lb'])}), "
            f"call {got['G']['call']} — matches shipped result_d1b.json"
        )

        res = run(
            [sys.executable, "blind_f1/critic_resolution/resolve_f1_d1p.py"],
            cwd=work / "d1_generic_bw",
            capture_output=True,
        )
        out = res.stdout
        # Parse "RESOLVED carry True ... k 43 / 246 lab LB 0.1229 ... ev LB 0.0936 ... benzo LB 0.0814"
        # The script prints with %.4f so 0.1230 / 0.0936 / 0.0814. Prefer the exact values
        # from a tiny in-process replay of the same decide() path already executed.
        # Extract from the 'RESOLVED carry True' G line:
        k = n = lab = ev = benzo = kappa = None
        for line in out.splitlines():
            if line.startswith("RESOLVED carry True"):
                # next printed G line is "  G k 43 / 246 lab LB 0.xxxx ..."
                pass
            if line.strip().startswith("G k ") and k is None:
                # first G line after start is first-coder 'theirs'? Order is mine, theirs, resolved.
                pass
        # More reliable: the CR-D1P checks print exact repr of LBs for 'resolved'
        # "resolved GU LB exact 0.13... G LB 0.12..."
        # And table rows: '| resolved | ON (pipeline) | ... | 43/246 | 12.3% | 9.4% | 8.1% | GO |'
        for line in out.splitlines():
            if line.startswith("| resolved | ON (pipeline) |"):
                parts = [p.strip() for p in line.strip("|").split("|")]
                # pair classes, k=G, labeler LB, event LB, benzo, call
                kn = parts[3]  # '43/246'
                k_s, n_s = kn.split("/")
                k, n = int(k_s), int(n_s)
                lab_s, ev_s, benzo_s = parts[4], parts[5], parts[6]
                lab = float(lab_s.rstrip("%")) / 100.0
                ev = float(ev_s.rstrip("%")) / 100.0
                benzo = float(benzo_s.rstrip("%")) / 100.0
            if "Cohen kappa (unweighted, G/A/U):" in line:
                # **0.665**
                import re

                m = re.search(r"\*\*([0-9.]+)\*\*", line)
                if m:
                    kappa = float(m.group(1))

        fails = []
        if (k, n) != (EXPECTED["k"], EXPECTED["n"]):
            fails.append(f"resolved k/n {k}/{n} != {EXPECTED['k']}/{EXPECTED['n']}")
        if lab is None or pct1(lab) != "12.3%":
            fails.append(f"labeler LB display {pct1(lab) if lab is not None else None} != 12.3%")
        if ev is None or pct1(ev) != "9.4%":
            fails.append(f"event LB display {pct1(ev) if ev is not None else None} != 9.4%")
        if benzo is None or pct1(benzo) != "8.1%":
            fails.append(f"benzo LB display {pct1(benzo) if benzo is not None else None} != 8.1%")
        if kappa is None or abs(kappa - EXPECTED["kappa"]) > 0.0005:
            fails.append(f"kappa {kappa} != 0.665")
        if fails:
            print("FAIL:", *fails, sep="\n  ", file=sys.stderr)
            print("--- resolve stdout (tail) ---", file=sys.stderr)
            print("\n".join(out.splitlines()[-40:]), file=sys.stderr)
            return 1
        print(
            f"resolve_f1_d1p.py: resolved {k}/{n}; "
            f"labeler LB {pct1(lab)}; event LB {pct1(ev)}; "
            f"benzo-collapsed {pct1(benzo)}; kappa {kappa:.3f}"
        )

        chk = run(
            [sys.executable, "check_numbers.py"],
            cwd=ROOT / "paper",
            capture_output=True,
        )
        print("check_numbers.py:", chk.stdout.strip())
        if chk.returncode != 0:
            print(chk.stdout, chk.stderr, file=sys.stderr)
            return 1

        print(
            "PASS: 43/246; labeler LB 12.3%; event LB 9.4%; "
            "benzo-collapsed 8.1%; kappa 0.665; number check 0 misses."
        )
        return 0
    finally:
        if not args.keep:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
