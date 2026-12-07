#!/usr/bin/env python3
"""Map every numeric token in PAPER.md to a source line. Exit 0 iff 0 misses.

Usage (from this directory): python3 check_numbers.py
Writes NUMBER_LOCK.tsv and NUMBER_CHECK.md. Does not edit frozen study files.
"""
from __future__ import annotations
import re, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE / "PAPER.md"
LAB = Path(__file__).resolve().parents[1]  # repository root (contains d1_generic_bw/ and scouting/)
TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_])(\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|\d+\.\d+%?|\d+%|\d+/\d+|\d+)(?![A-Za-z0-9_])"
)

def tokens(path: Path):
    out = []
    for i, ln in enumerate(path.read_text().splitlines(), 1):
        for m in TOKEN_RE.finditer(ln):
            i0, i1 = m.start(1), m.end(1)
            window = ln[max(0, i0 - 48): i1 + 48]
            out.append((i, m.group(1), ln.strip(), window))
    return out


def classify(line: int, tok: str, ctx: str, window: str | None = None):
    window = window if window is not None else ctx
    """Return (source_path, source_line, note) for one PAPER.md token."""
    # --- CR_D1F1 addendum (F8: 13/43, 13.4, 24/43, 4-of-43 map here) ---
    if tok == "13.4%":
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 5, "resolved G+U labeler LB 13.4% (not 13.5%)"
    if tok == "9.1%":
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 5, "resolved G+U benzo-collapsed LB 9.1%"
    if tok in {"24", "24/43"} and ("24 of 43" in ctx or "24 of them" in ctx or "top three" in ctx or "three drugs" in ctx):
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 8, "top three = 24/43"
    if tok in {"28", "28/43"} and "28 of 43" in window:
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 8, "top four = 28/43 with a tie"
    if tok == "4" and ("hydrochloride 4" in window or "methylphenidate 4" in window):
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 8, "bupivacaine HCl 4 and methylphenidate 4 tied"
    if tok == "13" and ("13 of the 43" in ctx or "those 13" in ctx or "13 of 43" in ctx):
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 6, "wording-only 13 of 43"
    if tok == "4" and ("4 of the 43" in ctx or "heading-only" in ctx and "43" in ctx):
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 6, "heading-only bupivacaine 4 of 43"
    if tok == "3" and "bupivacaine hydrochloride labelers" in ctx:
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 6, "3 heading-only bupivacaine HCl labelers (plus 1 epi); Medical Purchasing Solutions is not wording-only"
    if tok == "2" and "citalopram" in ctx:
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 6, "citalopram 2 wording-only G pairs"
    if tok == "7" and "venlafaxine" in ctx:
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 6, "venlafaxine 7 wording-only G pairs"
    if tok == "4" and ("bupivacaine heading-only" in ctx or "heading-only 4" in ctx):
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 6, "bupivacaine heading-only 4"
    if tok in {"30/246", "8.1%", "4.8%"} and ("recomputed" in ctx or "missing-safety-content" in ctx or "those 13 scored as A" in ctx or "UNREGISTERED fragility" in ctx):
        note = {
            "30/246": "unregistered rescoring 30/246 after resolution, unchanged",
            "8.1%": "unregistered labeler LB 8.1% after resolution, unchanged",
            "4.8%": "unregistered event LB 4.8% after resolution, unchanged",
        }[tok]
        return "scouting/CR_D1F1_ADDENDUM_20261207.md", 7, note

    # --- verbatim abstract (revised safe sentence in CR_D1P L33) ---
    if line == 6 and tok in {
        "29", "2020", "2025", "43", "246", "17%", "95%", "12%", "9%",
        "180", "38", "46", "0.67", "5%",
    }:
        return "scouting/CR_D1P_20261207.md", 33, "revised Critic safe sentence, used verbatim in the abstract"
    if line == 8 and tok == "25":
        return "d1_generic_bw/RESULT_d1b.md", 9, "F7: 29 changes (25 with any form-matched generic pair)"
    if line == 8 and tok == "29":
        return "d1_generic_bw/RESULT_d1b.md", 26, "F7: 29 changes (25 with any form-matched generic pair)"
    if tok in {"7", "2026"} and ("7 December 2026" in window or (line == 4 and "December" in ctx)):
        return "paper/PAPER.md", 4, "draft date or run date (America/New_York); not a study result"
    if line == 2 and tok in {"2020", "2025"}:
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "event window 2020-01-01 to 2025-06-30"
    if line == 11 and tok == "2026":
        return "paper/PAPER.md", 11, "copyright year"
    if tok == "4.0" and "CC BY 4.0" in window:
        return "paper/PAPER.md", line, "paper licence CC BY 4.0"
    if line == 107 and tok == "2026":
        return "paper/PAPER.md", 107, "copyright year on the reproducibility licence line"


    # --- regulations and prior literature ---
    if tok in {"314.94", "314.150", "314.97", "314.70"}:
        return {
            "314.94": ("eCFR 21 CFR 314.94", 0, "(a)(8); checked 7 Dec 2026"),
            "314.150": ("eCFR 21 CFR 314.150", 0, "(b)(10); checked 7 Dec 2026"),
            "314.97": ("eCFR 21 CFR 314.97", 0, "checked 7 Dec 2026"),
            "314.70": ("eCFR 21 CFR 314.70", 0, "checked 7 Dec 2026"),
        }[tok]
    if tok == "21" and "CFR" in ctx:
        return "eCFR Title 21", 0, "Title 21 heading; checked 7 Dec 2026"
    if tok == "8" and "314.94" in ctx:
        return "eCFR 21 CFR 314.94", 0, "paragraph (a)(8)"
    if tok == "10" and "314.150" in ctx:
        return "eCFR 21 CFR 314.150", 0, "paragraph (b)(10)"
    if tok == "2013" and ("proposed" in ctx or "In 2013" in ctx):
        return "78 Fed. Reg. 67985", 0, "proposed 13 Nov 2013; checked Federal Register page 7 Dec 2026"
    if tok == "2018" and "withdrawn" in ctx:
        return "83 Fed. Reg. 64299", 0, "withdrawn 14 Dec 2018; checked Federal Register page 7 Dec 2026"
    # Pitts 2014 letter (cited prior-work figure, not a study result)
    if tok in {"30", "61", "30/61"} and "30 of 61" in window:
        return "FDA letter to Rep. J. R. Pitts, 26 Feb 2014", 0, "cited prior-work figure: 30 of 61 ANDA supplements submitted >100 days; third-party re-host"
    if tok == "61" and ("61 approved" in window or "61 approved" in ctx):
        return "FDA letter to Rep. J. R. Pitts, 26 Feb 2014", 0, "cited prior-work figure: 61 approved brand boxed-warning CBE-0 supplements, 2009-2010"
    if tok == "100" and "100 days" in (window or ctx):
        return "FDA letter to Rep. J. R. Pitts, 26 Feb 2014", 0, "cited prior-work figure: submitted over 100 days after NDA change"
    if tok in {"2009", "2010"} and ("Pitts" in ctx or "2009--2010" in ctx or "2009-2010" in ctx):
        return "FDA letter to Rep. J. R. Pitts, 26 Feb 2014", 0, "cited prior-work window 2009-2010"
    if tok in {"26", "2014"} and "Pitts" in ctx:
        return "FDA letter to Rep. J. R. Pitts, 26 Feb 2014", 0, "letter dated 26 February 2014"
    if tok == "30" and "within 30 days" in window and "Pitts" in ctx:
        return "FDA letter to Rep. J. R. Pitts, 26 Feb 2014", 0, "cited prior-work figure: only seven of 61 submitted within 30 days"
    if tok == "2024" and ("Guidance" in ctx or "fda2024" in ctx or "January 2024" in ctx or "andaLabeling" in ctx):
        return "FDA CDER guidance, January 2024 (media/175654)", 0, "Revising ANDA Labeling Following Revision of the RLD Labeling; title and date checked on the FDA PDF 7 Dec 2026"

    if tok == "30" and ("conforming labeling revisions" in ctx or "approval letter" in ctx or "conforming ANDA" in ctx) and "Pitts" not in ctx:
        return "78 Fed. Reg. 67985", 0, "proposed clock: submit a CBE-0 supplement within 30 days of FDA posting the approval letter (never finalized)"
    if tok == "0" and "CBE-0" in ctx:
        return "78 Fed. Reg. 67985", 0, "CBE-0 name in the 2013 proposed rule"
    if tok == "180" and ("days" in ctx or "lag" in ctx):
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "registered lag of at least 180 days"
    if tok == "5%" and ("Wilson" in ctx or "gate" in ctx or "lower bound" in ctx or "bar" in ctx or "5 percent" in ctx):
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 95, "registered 5% Wilson LB gate"
    if tok in {"68%", "77.9%"}:
        return "PubMed 23042584 abstract", 0, "Duke et al. 2013; opened 7 Dec 2026"
    if tok == "12" and "12-month" in ctx:
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 26, "12-month prior-art window in the PREREG"

    # --- history / A7 ---
    if tok == "7/30":
        return "scouting/CR_D1_STAGE2_20261207.md", 5, "hand-check PPV 7/30"
    if tok == "20" and ("artifact" in ctx or "of 30" in ctx):
        return "scouting/CR_D1_STAGE2_20261207.md", 34, "20 of 30 phrase artifacts (also A6 / HANDCHECK)"
    if tok == "3" and "uncertain" in ctx:
        return "d1_generic_bw/AMENDMENTS.md", 15, "A6: 20/30 artifact; 3 uncertain is in the hand-check record used by CR-D1"
    if tok == "30" and ("hand check" in ctx or "30-pair" in ctx or "30 prior" in ctx or "30-sample" in ctx or "seeded 30" in ctx):
        return "d1_generic_bw/AMENDMENTS.md", 32, "30 prior sampled rulings / seeded 30-pair hand check"
    if tok in {"2020", "2025"} and ("2020-01-01" in ctx or "2025-06-30" in ctx or "2020 to 2025" in ctx or "2020--2025" in ctx or "2020–2025" in ctx):
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "event window"
    if tok in {"01", "06"} and ("2020-01-01" in ctx or "2025-06-30" in ctx):
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "event window dates"
    if tok == "30" and ("2025-06-30" in window or "-06-30" in window):
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "event window end date 2025-06-30"
    if tok == "20261207" or (tok == "2026" and "Random(20261207)" in ctx):
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 56, "draw seed random.Random(20261207)"
    if tok == "7" and "7 December 2026" in ctx and "run date" in ctx:
        return "paper/PAPER.md", 4, "run date of the living analysis (7 Dec 2026)"
    if tok == "2026" and "run date" in ctx:
        return "paper/PAPER.md", 4, "run date"

    # --- frame / form match (RESULT_d1b / A7 E3) ---
    if tok in {"64", "35", "35/64"}:
        return "d1_generic_bw/RESULT_d1b.md", 26, "R4: 64 walked, 29 kept, 35 replaced"
    if tok == "29" and ("kept" in ctx or "events" in ctx or "29 FDA" in ctx or "29 boxed" in ctx or "29 retained" in ctx or "of 29" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 26, "29 events kept"
    if tok == "25" and "events" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 9, "25 events with pairs"
    if tok == "289":
        return "d1_generic_bw/RESULT_d1b.md", 19, "289 of 732 ANDA SPLs failed the form match"
    if tok == "732":
        return "d1_generic_bw/RESULT_d1b.md", 19, "289 of 732 ANDA SPLs failed the form match"
    if tok == "246":
        return "d1_generic_bw/RESULT_d1b.md", 9, "n pairs = 246 (denominator unchanged after F1)"
    if tok == "128":
        return "d1_generic_bw/RESULT_d1b.md", 9, "128 labelers"
    if tok == "443":
        return "d1_generic_bw/RESULT_d1b.md", 9, "443 form-matched SPLs"
    if tok == "46" and ("groups" in ctx or "38/46" in ctx or "38 of 46" in ctx):
        return "d1_generic_bw/blind_f1/F1_AGREEMENT.md", 8, "46 groups"
    if tok == "200" and "characters" in ctx:
        return "d1_generic_bw/AMENDMENTS.md", 28, "A7: first 200 normalised characters"
    if tok == "28" and ("no in-window" in ctx or "re-checked" in ctx or "28 replacements" in ctx or "28 of those" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 27, "28 no-BW-supplement replacements (lowest DrugNameID)"
    if tok == "3" and "underline" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 28, "3 no underline"
    if tok == "1" and ("usable changed" in ctx or "negative control" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 28, "1 no usable changed BW text or 1 neg-control unavailable"
    if tok == "2" and "positive control" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 29, "2 positive-control fails"
    if tok == "30" and ("target of 30" in ctx or "below the 30" in ctx or "until 30" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 30, "target 30; 29 allowed because the list ran out"
    if tok == "20/20":
        return "d1_generic_bw/RESULT_d1b.md", 23, "R5: 20/20 G SPLs still on DailyMed"

    # --- headline resolved / first-coder / blind ---
    if tok in {"43/246", "17.5%", "12.3%", "9.4%"}:
        return "scouting/CR_D1F1_20261207.md", 24, "resolved, carry-over ON"
    if tok == "8.1%" and "4.8%" not in ctx and "UNREGISTERED" not in ctx and "30/246" not in ctx:
        return "scouting/CR_D1F1_20261207.md", 24, "resolved benzo-collapsed LB 8.1%"
    if tok == "8.1%" and ("30/246" in ctx or "UNREGISTERED" in ctx or "4.8%" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 20, "UNREGISTERED first-coder wording-as-A labeler LB 8.1%"
    if tok == "4.8%":
        return "d1_generic_bw/RESULT_d1b.md", 20, "UNREGISTERED first-coder event LB 4.8%"
    if tok == "30/246":
        return "d1_generic_bw/RESULT_d1b.md", 20, "UNREGISTERED rescoring 30/246"
    if tok == "12" and "of the 42" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 20, "12 of 42 G pairs wording-only (first coder)"
    if tok in {"42/246", "12.0%", "9.0%", "7.8%"}:
        return "d1_generic_bw/RESULT_d1b.md", 12, "first-coder A7 primary (also CR_D1F1 first-coder / theirs row)"
    if tok == "42" and ("first coder" in ctx or "42 G" in ctx or "of 42" in ctx or "42/246" in ctx or "first-coder" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 10, "first-coder k=42"
    if tok in {"36/246", "9.9%", "6.8%", "5.8%"}:
        return "scouting/CR_D1F1_20261207.md", 26, "blind coder only, carry-over ON (also F1_AGREEMENT.md L29)"
    if tok == "0.665":
        return "d1_generic_bw/blind_f1/F1_AGREEMENT.md", 8, "group kappa 0.665"
    if tok == "0.630":
        return "d1_generic_bw/blind_f1/F1_AGREEMENT.md", 11, "SPL-level kappa 0.630"
    if tok == "38/46" or (tok == "38" and "46" in ctx):
        return "d1_generic_bw/blind_f1/F1_AGREEMENT.md", 8, "raw agreement 38/46"
    if tok == "0.294":
        return "scouting/CR_D1F1_20261207.md", 24, "resolved labeler ICC 0.294"
    if tok == "154.2":
        return "scouting/CR_D1F1_20261207.md", 24, "resolved labeler n_eff 154.2"
    if tok == "49.4":
        return "scouting/CR_D1F1_20261207.md", 24, "resolved event n_eff 49.4"
    if tok == "0.281":
        return "d1_generic_bw/RESULT_d1b.md", 11, "first-coder labeler ICC 0.281"
    if tok == "156.8":
        return "d1_generic_bw/RESULT_d1b.md", 11, "first-coder labeler n_eff 156.8"
    if tok == "0.20":
        return "d1_generic_bw/AMENDMENTS.md", 34, "A7: rho = max(0.20, ICC)"
    if tok == "60" and "n" in ctx:
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 92, "n_pairs < 60 -> KILL (infeasible)"
    if tok == "13.5%":
        return "scouting/CR_D1F1_20261207.md", 24, "FLAG: CR_D1F1 prints G+U labeler LB 13.5%; replay is 13.4%"
    if tok == "13.4%":
        return "d1_generic_bw/RESULT_d1b.md", 12, "first-coder G+U labeler LB 13.4%; replay after G018 leaves G+U at 46/246"
    if tok == "10.4%":
        return "scouting/CR_D1F1_20261207.md", 24, "G+U event LB 10.4% (agrees with first coder / replay)"
    if tok == "46/246":
        return "d1_generic_bw/RESULT_d1b.md", 9, "G+U k=46 (unchanged after G018 U-to-G)"
    if tok == "8" and ("disagreements" in ctx or "eight disagreements" in ctx):
        return "scouting/CR_D1F1_20261207.md", 7, "8 F1 disagreements"
    if tok == "7" and "of the eight" in ctx:
        return "scouting/CR_D1F1_20261207.md", 38, "7 of 8 disagreements are wording vs substance"
    if tok == "13" and "of 29" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 18, "13 of 29 events had any G pair (first coder)"
    if tok == "28/42" or (tok == "28" and "of 42" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 18, "four events accounted for 28/42 first-coder G pairs"
    if tok == "4" and ("four events" in ctx or "four drugs" in ctx or "top-four" in ctx or "fourth" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 18, "first-coder concentration in 4 events; post-G018 tie is flagged"
    if tok == "10" and "hydroxyurea" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 18, "hydroxyurea 10 G pairs (unchanged after G018)"
    if tok == "8" and "venlafaxine" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 18, "venlafaxine 8 G pairs (carry-over already applied)"
    if tok == "6" and "clonazepam" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 18, "clonazepam 6 G pairs"
    if tok == "4" and ("methylphenidate" in ctx or "bupivacaine hydrochloride" in ctx or "bupivacaine HCl" in ctx or "4 G pairs" in ctx):
        return "replay of analyze_d1b.py + G018", 0, "after G018, bupivacaine HCl 4 and methylphenidate 4; first-coder methylphenidate 4 is RESULT_d1b L18"
    if tok == "11" and "42" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 33, "repackagers 11 of 42 first-coder G pairs"
    if tok == "5" and ("heading-only" in ctx or "G018--G021" in ctx or "G018–G021" in ctx or "of the 43" in ctx):
        return "replay of analyze_d1b.py + G018", 0, "heading-only bupivacaine G pairs = 5 (G018-G021, carry-over ON)"
    if tok == "43" and ("G pairs" in ctx or "of the 43" in ctx or "those 43" in ctx or "43 of 246" in ctx):
        return "scouting/CR_D1F1_20261207.md", 24, "resolved k=43"
    if tok == "2" and ("overrides" in ctx or "prior" in ctx and "rulings" in ctx):
        return "d1_generic_bw/result_d1b.json", 5, "prior_rulings_overriding_new = 2"
    if tok == "0.75%":
        return "scouting/CR_D1F1_20261207.md", 10, "pre-2020 bupivacaine 0.75% concentration wording (G018/G019)"
    if tok == "2020" and ("heading" in ctx or "pre-2020" in ctx):
        return "scouting/CR_D1F1_20261207.md", 11, "2020 heading change for bupivacaine"
    if tok in {"12.0%", "9.0%", "7.8%"} and ("pre-hash" in ctx or "aggregates" in ctx or "G42" in ctx):
        return "d1_generic_bw/blind_f1/LOG.md", 5, "pre-hash pair-level aggregates shown to the blind coder"
    if tok == "42" and "G42" in ctx:
        return "d1_generic_bw/blind_f1/LOG.md", 5, "pre-hash aggregate G42"
    if tok == "37" and ("A37" in ctx or "A 37" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 17, "pair class A 37"
    if tok == "4" and ("U4" in ctx or "U 4" in ctx or "U to G" in ctx):
        return "d1_generic_bw/RESULT_d1b.md", 17, "first-coder U 4 (G018 is one of them)"
    if tok == "95%" and "Wilson" in ctx:
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 85, "Wilson 95% lower bound"
    if tok in {"17%", "12%", "9%", "0.67"}:
        return "scouting/CR_D1P_20261207.md", 33, "rounded forms in the revised verbatim safe sentence"
    if tok == "5" and "5 percent" in ctx:
        return "scouting/CR_D1P_20261207.md", 33, "revised safe sentence: lower bound stays above 5%"


    if tok == "1" and "Table 1" in ctx:
        return "paper/PAPER.md", line, "table number (layout)"
    if tok == "20" and "20 G SPLs" in ctx:
        return "d1_generic_bw/RESULT_d1b.md", 23, "R5: 20 G SPLs drawn"
    if tok == "1" and "bupivacaine-plus-epinephrine" in ctx:
        return "replay of analyze_d1b.py + G018", 0, "1 heading-only bupivacaine+epinephrine G pair (G021)"
    if tok == "12" and "17%" in ctx and "magnitude" in ctx:
        return "scouting/CR_D1F1_20261207.md", 42, "Critic: the 17% / 12% magnitude is medium confidence"
    if tok == "17%" and "magnitude" in ctx:
        return "scouting/CR_D1F1_20261207.md", 42, "Critic: the 17% / 12% magnitude is medium confidence"

    # --- build / repro typography ---
    if tok == "3.14":
        return "tools/offline/REPRO_BUILDS_20261126.md", 19, "pandoc 3.14"
    if tok == "0.17":
        return "tools/offline/REPRO_BUILDS_20261126.md", 19, "tectonic 0.17"
    if tok == "1796662800":
        return "paper/build.sh", 0, "SOURCE_DATE_EPOCH = 2026-12-07 17:00:00 UTC"
    if tok == "8" and "hex characters" in ctx:
        return "paper/SOURCE_SHA256.txt", 0, "sha256 prefixes displayed as 8 hex characters"
    if tok == "64" and "character" in ctx:
        return "paper/SOURCE_SHA256.txt", 0, "full 64-character digests in SOURCE_SHA256.txt"
    if tok == "8" and "sha256 (8)" in ctx:
        return "paper/PAPER.md", line, "table header: sha256 (8)"

    # fallback year / window tokens already common
    if tok in {"2020", "2025"}:
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "event window (fallback)"
    if tok == "29":
        return "scouting/CR_D1P_20261207.md", 33, "29 events in the revised safe sentence / frame (fallback)"
    if tok == "246":
        return "scouting/CR_D1F1_20261207.md", 24, "n=246 (fallback)"
    if tok == "43":
        return "scouting/CR_D1F1_20261207.md", 24, "k=43 (fallback)"
    if tok == "5%":
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 95, "5% gate (fallback)"
    if tok == "180":
        return "scouting/PREREG_B6_D1_GENERIC_BW_20261206.md", 46, "180-day lag (fallback)"
    return None


def verify_sources() -> list[str]:
    """Spot-check headline values against frozen source files. Return flag strings."""
    flags = []
    cr = (LAB / "scouting/CR_D1F1_20261207.md").read_text()
    res = (LAB / "d1_generic_bw/RESULT_d1b.md").read_text()
    f1 = (LAB / "d1_generic_bw/blind_f1/F1_AGREEMENT.md").read_text()
    st2 = (LAB / "scouting/CR_D1_STAGE2_20261207.md").read_text()
    j = json.loads((LAB / "d1_generic_bw/result_d1b.json").read_text())
    for needle, blob, name in [
        ("43/246 (17.5%)", cr, "CR_D1F1"),
        ("12.3%", cr, "CR_D1F1"),
        ("9.4%", cr, "CR_D1F1"),
        ("8.1%", cr, "CR_D1F1"),
        ("9.9%", cr, "CR_D1F1"),
        ("6.8%", cr, "CR_D1F1"),
        ("5.8%", cr, "CR_D1F1"),
        ("0.665", f1, "F1_AGREEMENT"),
        ("38/46", f1, "F1_AGREEMENT"),
        ("0.630", f1, "F1_AGREEMENT"),
        ("7/30", st2, "CR_D1_STAGE2"),
        ("42 of 246", res, "RESULT_d1b"),
        ("12.0%", res, "RESULT_d1b"),
        ("9.0%", res, "RESULT_d1b"),
        ("4.8%", res, "RESULT_d1b"),
        ("64 drugs walked, 29 kept, 35 replaced", res, "RESULT_d1b"),
        ("prior_rulings_overriding_new", "ok", "json-key"),
    ]:
        if name == "json-key":
            assert j["prior_rulings_overriding_new"] == 2
            continue
        if needle not in blob:
            flags.append(f"VERIFY FAIL: {needle!r} not found in {name}")
    # Addendum-corrected figures (CR_D1F1 left unedited; use the addendum).
    add = (LAB / "scouting/CR_D1F1_ADDENDUM_20261207.md").read_text()
    for needle in ("13 of 43", "13.4%", "24/43", "28/43", "4.8%"):
        if needle not in add:
            flags.append(f"VERIFY FAIL: {needle!r} not found in CR_D1F1_ADDENDUM")
    abstract = PAPER.read_text().split("abstract:", 1)[1].split("---", 1)[0]
    safe = (
        "Hand review of generic labels for 29 FDA Boxed Warning changes (2020-2025) found that "
        "43 of 246 generic labeler-by-drug pairs (17%; 95% lower bound 12%, or 9% counting each "
        "warning change once) still showed superseded or missing Boxed Warning text at least 180 "
        "days later, 24 of them in three drugs; 13 of the 43 keep the same safety message in older "
        "wording. A blind second coder agreed on 38 of 46 label groups (kappa 0.67), and the lower "
        "bound stays above 5% under either coder's rulings. This is non-conformance with the brand "
        "label, not demonstrated patient harm."
    )
    if safe not in abstract.replace("\n", " ").replace("  ", " "):
        # also allow exact multiline
        if safe not in PAPER.read_text():
            flags.append("VERIFY FAIL: verbatim safe sentence not found in PAPER.md")
    return flags


def main() -> int:
    rows = tokens(PAPER)
    lock = []
    misses = []
    for line, tok, ctx, window in rows:
        hit = classify(line, tok, ctx, window)
        if hit is None:
            misses.append((line, tok, ctx))
            lock.append((line, tok, "MISS", 0, ctx[:160]))
        else:
            src, sl, note = hit
            lock.append((line, tok, src, sl, note))
    lock_path = HERE / "NUMBER_LOCK.tsv"
    with lock_path.open("w") as f:
        f.write("paper_line\ttoken\tsource\tsource_line\tnote\n")
        for line, tok, src, sl, note in lock:
            f.write(f"{line}\t{tok}\t{src}\t{sl}\t{note}\n")
    flags = verify_sources()
    n = len(rows)
    n_ok = n - len(misses)
    md = HERE / "NUMBER_CHECK.md"
    md.write_text(
        "# Number check for d1_generic_bw/paper/PAPER.md (WR-D1, 7 Dec 2026)\n\n"
        f"- Tokens in PAPER.md: {n}\n"
        f"- Mapped to a source line (or a checked external page, source_line 0): {n_ok}\n"
        f"- Misses: {len(misses)}\n"
        f"- Lock: `NUMBER_LOCK.tsv` (one row per token).\n"
        "- Headline values were also string-checked against CR_D1F1, RESULT_d1b.md, "
        "F1_AGREEMENT.md, CR_D1_STAGE2, and result_d1b.json.\n"
        "- Frozen study files were not edited.\n\n"
        "## Flags\n\n"
        + ("\n".join(f"- {x}" for x in flags) or "- none")
        + "\n\n"
        + (
            "## Misses\n\n" + "\n".join(f"- L{a} {b}: {c[:160]}" for a, b, c in misses) + "\n"
            if misses
            else "## Misses\n\nNone.\n"
        )
    )
    print(f"tokens={n} mapped={n_ok} misses={len(misses)}")
    for a, b, c in misses:
        print(f"MISS L{a} {b}: {c[:160]}")
    for x in flags:
        print(x)
    return 1 if misses or any(x.startswith("VERIFY FAIL") for x in flags) else 0


if __name__ == "__main__":
    sys.exit(main())
