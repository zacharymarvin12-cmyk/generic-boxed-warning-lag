---
title: "Superseded or Missing Boxed Warning Text on U.S. Generic Drug Labels after Brand Safety Labeling Changes, 2020--2025"
author: "Zachary Marvin"
date: "7 December 2026 (America/New_York)"
abstract: |
  Hand review of generic labels for 29 FDA Boxed Warning changes (2020-2025) found that 43 of 246 generic labeler-by-drug pairs (17%; 95% lower bound 12%, or 9% counting each warning change once) still showed superseded or missing Boxed Warning text at least 180 days later, 24 of them in three drugs; 13 of the 43 keep the same safety message in older wording. A blind second coder agreed on 38 of 46 label groups (kappa 0.67), and the lower bound stays above 5% under either coder's rulings. This is non-conformance with the brand label, not demonstrated patient harm.

  This paper reports a pre-registered labeler-by-event screen of current ANDA structured product labels on openFDA and DailyMed for 29 changes (25 with any form-matched generic pair), after a measurement amendment (A7) and a Critic-resolved blind second coding (F1). It is not clinical or regulatory guidance.
---

Research screen only; not clinical or regulatory guidance. **Code: MIT. Paper: CC BY 4.0.** Copyright © 2026 Zachary Marvin.

# Introduction

U.S. generic drug labeling is required to be the same as the labeling of the reference listed drug (RLD), except for a short list of permissible differences such as manufacturer information, package size, inactive ingredients, and patent- or exclusivity-protected omissions [@ecfr31494; @fdaGenericLabeling; @fda2024andaLabeling]. FDA may propose to withdraw approval of an abbreviated new drug application (ANDA) if that labeling is no longer consistent with the listed drug, again with limited exceptions [@ecfr314150]. ANDA holders notify FDA of labeling changes through supplements under the same change-being-effected and prior-approval framework that applies to new drug applications [@ecfr31497; @ecfr31470]. FDA's public labeling resources state that ANDA holders are expected to update generic labeling promptly after FDA approves a change to the corresponding RLD labeling, and to check the last approved RLD labeling on Drugs@FDA [@fdaGenericLabeling; @fda2024andaLabeling].

In 2013, FDA proposed to let ANDA holders distribute certain safety-related labeling changes by a "changes being effected" (CBE-0) supplement even when the revised generic labeling temporarily differed from the RLD, and to require other ANDA holders to submit a CBE-0 supplement with conforming labeling revisions within 30 days of FDA's posting of the approval letter for the RLD labeling change on FDA's website [@fda2013proposed]. That proposed rule was withdrawn in December 2018 [@fda2018withdrawal]. The "same as" standard in 21 CFR 314.94(a)(8) and the withdrawal authority in 21 CFR 314.150(b)(10) remain in force. Current FDA labels are posted as Structured Product Labels (SPLs) in DailyMed, the National Library of Medicine's public database of labeling submitted to FDA [@dailymed].

Whether generic Boxed Warning (BW) text actually tracks a dated brand BW change, at the labeler-by-drug unit and after a lag of at least 180 days, is a narrower question than overall safety-section concordance, and it is the question this study was pre-registered to answer. The registered decision was whether a DailyMed or openFDA RLD-concordance flag for Boxed Warning changes is warranted, with the gate on a 5% Wilson lower bound at a labeler-clustered effective sample size. The claim throughout is non-conformance with the brand label. Patient harm was not studied and is not claimed.

# Related Work

Duke, Friedlin, and Li compared adverse-reaction and post-marketing sections across DailyMed SPLs for bioequivalent products and reported frequent discordance in the number of labeled adverse reactions (68% of multi-manufacturer drugs; 77.9% of generic manufacturers differed from the brand), with causes that included missing tables, outdated post-marketing reports, and formatting issues [@duke2013consistency]. That estimand is broad ADR-table consistency at a single snapshot, not lag after a specified Boxed Warning change.

In a 26 February 2014 letter to Rep. Joseph Pitts, FDA reported that for 61 approved brand boxed-warning CBE-0 supplements in 2009--2010 for drugs with a marketed generic, roughly half (30 of 61) of the conforming ANDA supplements were submitted over 100 days after FDA approved the NDA change, and only seven within 30 days [@fda2014pitts]. That figure is a cited report of FDA's 2009--2010 supplement-submission review, not a result of the present study. The copy used here is a text extraction of a scan re-hosted by a third party; no fda.gov copy was located (Scout read a WebFetch extraction; Writer confirmed the figures by text extraction of the same re-hosted file).

FDA's Safety Labeling Changes database, which was the event source for this study, covers new drug applications and Center for Drug Evaluation and Research-regulated biologics; ANDAs are not included in that index. The public FDA generic-labeling page and the openFDA and DailyMed records used here do not provide an ANDA-versus-RLD Boxed Warning concordance field [@fdaGenericLabeling; @dailymed]. The 12-month prior-art search recorded in the pre-registration did not find a later study of this estimand; this draft does not treat that search as exhaustive.

# Data and Methods

## Pre-registration, amendments, and study history

The screen was pre-registered as HS-D1 (PREREG sha256 `1ce90091`). The unit is a form-matched generic (ANDA) labeler $\times$ event pair. An event is an FDA-approved Boxed Warning safety labeling change for an RLD, approved 2020-01-01 to 2025-06-30, so that every retained event is at least 180 days old on the run date (7 December 2026). Events were drawn from a shuffled eligible list (`random.Random(20261207)`) and walked until 30 were kept or the list ran out. Exposure was originally a frozen-phrase match against current ANDA SPLs.

A seeded 30-pair hand check then found that most phrase-flagged labels were matcher artifacts (brand names, punctuation, or product-name wording inside the frozen phrase, and one RLD mismatch), not missing Boxed Warning content. Critic recorded the call as INCONCLUSIVE (measurement) because hand-check positive predictive value was 7/30, and overrode the registered phrase-match GO (`CR_D1_STAGE2_20261207.md`, sha256 `e85b4b90`). Amendment A7 was then pre-registered (AMENDMENTS.md sha256 `f3d8248c`, logged before any new label text or NDC metadata was read). A7 restored the frozen dosage-form match (PREREG s7d), required hand adjudication of every remaining exposed pair, left the gate function unchanged, and directed that the registered-phrase rate and the post-hoc A6b rate not be quoted as results. After the A7 re-measurement and the F1 blind coding described below, Critic recorded GO on the A7-validated measure (`CR_D1B_FINAL_20261207.md`, sha256 `a4a056d2`; `CR_D1F1_20261207.md`, sha256 `efab8407`).

## Frame, form match, and adjudication

Sixty-four drugs were walked and 29 events were kept (25 of those events have at least one form-matched pair). Under A7, a pair exists only if the labeler has at least one current ANDA SPL for the event drug whose route and dosage form match the event RLD. Dosage forms were taken from the public openFDA NDC directory (metadata only). Of 732 ANDA SPLs, 289 failed the form match. The remaining denominator is 246 form-matched labeler-by-event pairs (128 labelers, 443 form-matched SPLs).

Every exposed form-matched SPL was grouped by the first 200 normalised characters of its Boxed Warning text ("NO BW" if none). Each of the 46 groups was read and ruled G, A, or U:

- G: the change is absent --- superseded BW wording, or no BW section and the change content absent from any boxed-warning-headed text.
- A: the change content is present in the BW (wording variants allowed: brand or generic name, punctuation, product-name words).
- U: cannot tell.

Pair class is G if any exposed form-matched SPL of the labeler is G; else U if any is U; else A. The 30 prior hand-check pair rulings carry over where the pair is still in scope. First-coder group rulings are in `ADJUDICATION_d1b.tsv` (sha256 `6d250538`).

Adjudication was probe-assisted: one regular-expression probe per event (`adjud_aid_d1b.py`) was available to the first coder. The first coder was the single, unblinded analyst.

## Gate and clustered lower bounds

The registered gate is unchanged: `decide()` returns GO if the Wilson 95% lower bound on the G rate, computed at a Kish effective sample size with labeler clustering and $\rho = \max(0.20, \mathrm{ICC})$, is at least 5%, with $n \ge 60$ and the frame accepted. A sensitivity uses $k =$ G+U with its own ICC. Beside the gate, A7 requires an event-clustered lower bound and the same bound after collapsing seven benzodiazepine events (alprazolam, clonazepam, lorazepam, diazepam, clobazam, chlordiazepoxide plus clidinium, and triazolam) into one cluster. If the labeler lower bound is at least 5% but the event-clustered lower bound is below 5%, the claim must say that the result rests on few independent changes. Implementation is `decide.py` (sha256 `e1d77125`) and `_lib/icc.py` (sha256 `6ad10ba9`).

## Blind second coder and resolution (F1)

A second coder re-ruled all 46 groups from text-only blinded inputs (`BLIND_INPUT_f1.tsv`, sha256 `40e01b72`), without class, notes, or probe results. Rulings were hashed (`BLIND_RULINGS_f1.tsv`, sha256 `9ed9f3ea`) before they were joined to the first coder. Critic resolved the eight disagreements under A7 (`CR_D1F1_20261207.md`). The headline results below use the resolved rulings with prior-sample carry-over on, as in the registered pipeline.

# Results

Headline numbers in this section are taken from Critic's F1 resolution (`CR_D1F1_20261207.md`) and the addendum that corrects it (`CR_D1F1_ADDENDUM_20261207.md`, sha256 `38322bbe`), and were re-checked against those files and against `blind_f1/critic_resolution/resolve_f1_d1p.py` (sha256 `2353f226`), with prior-sample carry-over on.

**Table 1. Primary and clustered Wilson 95% lower bounds after F1 resolution (carry-over on).** Sources: `CR_D1F1_20261207.md` (resolved and blind-coder-only rows); first-coder row from `RESULT_d1b.md` / `result_d1b.json`. The gate uses the labeler-clustered G lower bound.

| Rulings | $k$=G / $n$ | Labeler LB | Event LB | Benzo LB | Call |
|---|---|---|---|---|---|
| Resolved (pipeline) | 43/246 (17.5%) | 12.3% | 9.4% | 8.1% | GO |
| First coder only | 42/246 | 12.0% | 9.0% | 7.8% | GO |
| Blind coder only (bound) | 36/246 | 9.9% | 6.8% | 5.8% | GO |

For the resolved row, the labeler ICC is 0.294 and $n_{\mathrm{eff}}$ is 154.2; the event $n_{\mathrm{eff}}$ is 49.4 (`CR_D1F1_20261207.md`). The G+U labeler lower bound is 13.4% (event 10.4%; benzo-collapsed 9.1%) (`CR_D1F1_ADDENDUM_20261207.md`). For the first coder, the labeler ICC is 0.281 and $n_{\mathrm{eff}}$ is 156.8 (`RESULT_d1b.md`).

The resolved result differs from the first coder's 42/246 only at G018 (one HealthFirst bupivacaine pair, U to G). Under the blind coder's rulings alone, the labeler lower bound is 9.9%, the event lower bound is 6.8%, and the benzo-collapsed lower bound is 5.8%, each still at or above 5%. Group-level Cohen's kappa is 0.665 (raw agreement 38/46); SPL-level kappa is 0.630 (`blind_f1/F1_AGREEMENT.md`, sha256 `27b8fd34`). Seven of the eight disagreements reflect a definitional split (wording versus substance), which A7 fixes as wording; one was an image-only Boxed Warning.

After resolution, 24 of 43 G pairs are in three drugs (hydroxyurea, venlafaxine, clonazepam: 10, 8 and 6). The top four are 28 of 43 with a tie (bupivacaine hydrochloride 4 and methylphenidate 4) (`CR_D1F1_ADDENDUM_20261207.md`). On the first-coder A7 pass, 13 of 29 events had any G pair, and four events accounted for 28 of 42 G pairs (`RESULT_d1b.md`). Repackagers, under the frozen name list, were 11 of the 42 first-coder G pairs; that share was not restated after G018.

A seeded DailyMed currency check (R5) on 20 G SPLs found 20/20 on DailyMed, none with a newer DailyMed version than openFDA's `effective_time`, and no G reclassified to U.

# Required disclosures

**History.** The registered phrase-match instrument initially returned GO. Critic then recorded INCONCLUSIVE (measurement) because a seeded hand check found positive predictive value 7/30 (20 of 30 sampled exposed pairs were phrase artifacts; 3 were uncertain). Amendment A7 restored dosage-form matching and required hand adjudication of every remaining exposed pair. After A7 and F1 resolution, the recorded call is GO on the A7-validated measure.

**F3 (SPLIT = U deviation and two overrides).** For bupivacaine and clonazepam groups with no Boxed Warning section (groups G017 and G025), SPLs that had the change text elsewhere in the label were ruled U, while A7's wording --- and the hydroxyurea ruling in the same pass --- would make them G. This is a conservative deviation from A7. Separately, two prior 30-sample pair rulings differed from the new group rulings and, per A7, were kept. Both overrides were conservative (away from G), as confirmed by `blind_f1/critic_resolution/resolve_f1_d1p.py` (sha256 `2353f226`): Bryant Ranch Prepack $\times$ clonazepam, group ruling G, prior ruling A kept; and A-S Medication Solutions $\times$ venlafaxine hydrochloride, group ruling G, prior ruling U kept.

**F4 (probe-assisted adjudication).** First-coder rulings were probe-assisted adjudication (`adjud_aid_d1b.py`), not an unassisted hand read.

**F5 (frame limit, 35/64 replaced).** Sixty-four drugs were walked, 29 kept, and 35 replaced: 28 had no in-window Boxed Warning supplement on the detail page that was fetched (only the lowest DrugNameID per application was fetched, so changes listed under other brand-name IDs may have been missed); 3 had no underline; 1 had no usable changed BW text; 2 failed the positive control; 1 had the negative control unavailable. The 28 replacements were not re-checked on other DrugNameIDs. Twenty-nine is below the target of 30, which the protocol allows because the list ran out.

**"Superseded" includes heading-only changes (bupivacaine).** Under A7, superseded wording is G even when the older text still carries the same safety message. That definition includes heading-only or format changes. For bupivacaine, groups G018--G021 were resolved as G because the 2020 heading "WARNING: RISK OF CARDIAC ARREST WITH USE OF ... IN OBSTETRICAL ANESTHESIA" is absent, while pre-2020 wording about the 0.75% concentration remains. After F1 resolution and prior-sample carry-over, that heading-only bupivacaine set accounts for 4 of the 43 G pairs (3 bupivacaine hydrochloride labelers, including HealthFirst G018, and 1 bupivacaine-plus-epinephrine labeler); a fourth bupivacaine hydrochloride labeler is G through a label with no Boxed Warning section (`CR_D1F1_ADDENDUM_20261207.md`).

**G018 image.** G018 was resolved from a Boxed Warning image (DailyMed `WARNINGS.jpg`) that neither coder saw. The blinded inputs were text-only and the BW section appeared empty; Critic fetched and read the image.

**Pre-hash aggregate exposure.** Before the blind rulings were hashed, the second coder had seen only pair-level aggregates from laboratory logs (246 pairs, G42/A37/U4, labeler lower bound 12.0%, event lower bound 9.0%, benzo-collapsed 7.8%). No group IDs, notes, or probe results were seen. Critic judged that disclosure sufficient; the disagreements ran against the exposed aggregate (the blind coder was more lenient, ruling A).

**UNREGISTERED fragility: event lower bound 4.8%.** After resolution, 13 of the 43 G pairs rest only on superseded wording that still carries the same safety message (citalopram 2, bupivacaine heading-only 4, venlafaxine 7). Counting those 13 as A is a different estimand (missing safety content, not wording conformance). That unregistered rescoring, recomputed after resolution, gives 30/246, labeler lower bound 8.1%, and **event-clustered lower bound 4.8% ($<$ 5%)**, unchanged from the first-coder figure (`CR_D1F1_ADDENDUM_20261207.md`). This figure is labelled UNREGISTERED. The registered event-clustered lower bound on the A7 wording estimand is 9.4% after resolution (9.0% on the first coder).

# Limitations

This is a research screen of label text, not a study of dispensing, prescribing, or patient outcomes. It does not demonstrate patient harm.

The 17% / 12% magnitude is sensitive to how superseded wording is scored and to concentration in a few drugs. After resolution, 13 of the 43 G pairs are wording-only (citalopram 2, bupivacaine heading-only 4, venlafaxine 7), as reconciled in `CR_D1F1_ADDENDUM_20261207.md` (sha256 `38322bbe`). On a missing-safety-content estimand (those 13 scored as A), the unregistered per-change (event-clustered) lower bound is below 5% (4.8%).

Generalisation to all 2020--2025 Boxed Warning changes is limited by the frame (35 of 64 walked drugs were replaced, and 28 of those were not re-checked on other DrugNameIDs) and by the 29 retained events. Dosage-form data come from the openFDA NDC directory. Time typographical errata E1--E3 in A7 are recorded in AMENDMENTS.md and do not change the gate.

# Reproducibility Statement

Code, frozen inputs, and results live in `/workspace/lab/d1_generic_bw/`. The pre-registration is `/workspace/lab/scouting/PREREG_B6_D1_GENERIC_BW_20261206.md`. This paper directory is `/workspace/lab/d1_generic_bw/paper/`. Build the PDF with `./build.sh` (pandoc 3.14 and tectonic 0.17; `SOURCE_DATE_EPOCH=1796662800`). No paid compiler or subscription is used. Code: MIT. Paper: CC BY 4.0. Copyright © 2026 Zachary Marvin.

Key sha256 prefixes (8 hex characters), all verified on disk at the time of this draft. Full 64-character digests are in `SOURCE_SHA256.txt` in this directory (and are repeated in `SHA256SUMS` for the paper files themselves).

| File | sha256 (8) |
|---|---|
| `scouting/PREREG_B6_D1_GENERIC_BW_20261206.md` | `1ce90091` |
| `d1_generic_bw/AMENDMENTS.md` | `f3d8248c` |
| `d1_generic_bw/RESULT_d1b.md` | `4c0871d8` |
| `d1_generic_bw/result_d1b.json` | `c5e19260` |
| `d1_generic_bw/ADJUDICATION_d1b.tsv` | `6d250538` |
| `d1_generic_bw/pairs_d1b.tsv` | `1dbda4af` |
| `d1_generic_bw/decide.py` | `e1d77125` |
| `d1_generic_bw/analyze_d1b.py` | `f114d159` |
| `d1_generic_bw/adjudication_d1b.py` | `bf500261` |
| `d1_generic_bw/adjud_aid_d1b.py` | `fd5f63b2` |
| `d1_generic_bw/blind_f1/F1_AGREEMENT.md` | `27b8fd34` |
| `d1_generic_bw/blind_f1/BLIND_INPUT_f1.tsv` | `40e01b72` |
| `d1_generic_bw/blind_f1/BLIND_RULINGS_f1.tsv` | `9ed9f3ea` |
| `scouting/CR_D1_STAGE2_20261207.md` | `e85b4b90` |
| `scouting/CR_D1B_FINAL_20261207.md` | `a4a056d2` |
| `scouting/CR_D1F1_20261207.md` | `efab8407` |
| `scouting/CR_D1F1_ADDENDUM_20261207.md` | `38322bbe` |
| `scouting/CR_D1P_20261207.md` | `2d92bbb1` |
| `d1_generic_bw/blind_f1/critic_resolution/resolve_f1_d1p.py` | `2353f226` |
| `/workspace/lab/_lib/icc.py` | `6ad10ba9` |

This draft was prepared in an internal autonomous research lab. Frozen results, JSON, PREREG, AMENDMENTS, ADJUDICATION, and MANIFEST files were not edited for this write-up.

# Plain-language summary

After the FDA changes a brand-name drug's boxed warning, generic labels are required to match that warning, with only limited exceptions. This study looked at current generic labels for 29 boxed-warning changes from 2020 to 2025. After a human review, and after a second reviewer who did not see the first reviewer's answers, 43 of 246 generic labeler-and-drug combinations still had outdated or missing boxed-warning text at least 180 days later, 24 of them in three drugs; 13 of the 43 keep the same safety message in older wording. The lower end of the statistical bound stays above 5 percent under either reviewer's calls. The study measures whether the generic label matches the brand label. It does not show that any patient was harmed.

# References
