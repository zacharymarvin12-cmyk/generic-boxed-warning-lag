# PREREG B6-D1: generic-label Boxed Warning lag (labeler × event exposure screen)
STAGE: prereg  VERDICT: (pending, NOT RUN)

Scout, Sun Dec 6 2026, ET. This draft comes from SC-B6PACK and Critic CR-B6PACK (`scouting/CR_B6PACK_20261206.md`, sha256 59f42f09…). Critic ruled D1 "REVISE-light, then GO", with fixes F1–F5. All five are built in below. No second Critic plan pass is required; Critic sees this again at Stage 2.
- **Status:** hashed, **not run**. The owner is dispatched by LI (about 9 AM ET Mon Dec 7).
- **Constraints:** $0. Public no-login reads only. No account, key or click-through. Nothing published. No outside contact.
- **Template:** `_templates/SCREEN.md` (Step 0 / Prior art / Power headings) plus the `preregistered-kill-test` checklist. Section layout follows `ideation/cs_exp1/PREREG.md`.
- **Changes after hashing:** append-only `scouting/PREREG_B6_D1_AMENDMENTS.md`, each entry timestamped ET. Never edit this file.

## Step 0: publisher or author self-evaluation
- **Question:** does FDA or NLM already publish ANDA-vs-RLD Boxed Warning concordance?
- **Sources opened** (2026-12-06, raw in `scouting/raw/board6_domains_20261206/`):
  - FDA SrLC index, `https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/index.cfm` (200): "Only NDAs and CDER regulated BLAs are included in this database. ANDAs are not included."
  - FDA generic-labeling page `https://www.fda.gov/drugs/fdas-labeling-resources-human-prescription-drugs/generic-drugs-specific-labeling-resources` (200): the burden is on ANDA holders.
  - openFDA and DailyMed: no concordance field.
- **Verdict:** PASS (continue).

## Decision value (SOURCING_V2_A1)
- **P1, actors:** FDA Office of Generic Drugs (enforcement or a concordance check), NLM DailyMed and openFDA (a label flag), repackager and ANDA-holder QA.
- **P2, decision stated in advance:** "Does DailyMed/openFDA need an RLD-concordance flag for Boxed Warning changes?" The outcomes map as follows:
  - GO: flag warranted.
  - KILL (rare): no flag needed.
  - KILL (infeasible) or INCONCLUSIVE (frame): no answer to P2.
- **P3, current use:** 37,300 live human prescription SPLs on openFDA (`last_updated` 2026-12-04). Generic and repackager SPLs are the labels actually dispensed.

## Prior art (12 months, 2025-12-06 to 2026-12-06)
- **Queries:**
  - Europe PMC `pa_epmc_d1a` (407 hits; top 25 off-target), `pa_epmc_d1b` (0), `pa_epmc_d1c` (3; none on lag).
  - arXiv `pa_arxiv_d1` (4; 2603.19539 FDARxBench is an LLM benchmark).
- **Overlap / gap:** older work is Duke et al. 2012, on broad adverse-reaction-table discordance, a different estimand. Lab D23 (FAERS label-lag) was confirmed not prior art by Critic.
- **Verdict:** continue. Confidence is medium: only Europe PMC and arXiv were searched.

## 0. What was already seen (disclosure; both drugs EXCLUDED from the frame)
All peeked data is from `scouting/raw/board6_domains_20261206/`, pulled 2026-12-06 19:09–19:17 EST.
- **Montelukast** (Boxed Warning approved March 2020), 68 current SPLs (67 ANDA + 1 NDA, Organon):
  - 13 SPLs lack the phrase "SERIOUS NEUROPSYCHIATRIC EVENTS": 13/68, Wilson [11.53%, 30.01%]. On the ANDA-only denominator it is 13/67, LB 11.71%.
  - At the labeler unit, 2 of 36 labelers are exposed (Proficient Rx 10/11, NuCare 3/4): Wilson [1.54%, 18.14%].
  - One-way ANOVA ICC at the labeler unit is 0.679. Kish n_eff is 43.8 at ρ = 0.20 and 23.6 at ρ = 0.679, with LB 8.11% at n_eff 23.6.
  - Critic reproduced all of these figures, and `_lib/test_icc.py` checks them.
  - 15 SPLs lack the openFDA `boxed_warning` field; 2 of those (AvPAK, AvKARE) do contain the phrase.
- **Ferric carboxymaltose** (Boxed Warning approved August 2026): 0/4 non-RLD SPLs stale.
- **Rx frame labeler counts:** top labeler 11.4% (Bryant Ranch Prepack), top 10 38.2%.
- **Reading:** this disclosed peek makes GO plausible at the SPL unit and KILL plausible at the labeler unit. The gate unit (labeler × event) was ruled by Critic (Q2) as the harder unit, chosen for clustering reasons, not because of the result. **The SPL unit can never be promoted to the gate.**

## 1. Event frame and draw
- **Event:** an FDA-approved Boxed Warning (BW) safety labeling change for an NDA or BLA RLD, approved 2020-01-01 to 2025-06-30. All events are therefore ≥180 days old on any run date after 2025-12-27.
- **Primary source: FDA SrLC search, by read-only POST** (Critic Q3 ruling).
  - Form fields: `section=BW`, `date_range_from`, `date_range_to`, `TextSearch`, `drug_name` as needed.
  - Requests use UA `lab-scout/0.1 (research)`, are spaced ≥2 s apart, and every response is saved raw.
  - **Stop on any challenge, captcha, 4xx or 5xx. Never retry around it.**
- **Eligibility:**
  - (a) The RLD has ≥1 current ANDA-numbered SPL on openFDA. Match on `openfda.generic_name` plus the same route.
  - (b) Not montelukast and not ferric carboxymaltose.
  - (c) One event per drug: the latest eligible BW change in the window. The frame list is sorted by (generic name, approval date).
- **Draw:**
  - Order the full eligible list with `random.Random(20261207).shuffle(list)`.
  - Walk the shuffled list, keeping events that pass the F1 controls, until 30 are kept or the list runs out.
  - Record the sha256 of the eligible frame list, and of the walk log with each replacement and its reason, **before any ANDA label is fetched**.
- **Fallback, only if the SrLC POST stops on a challenge or error:** use openFDA RLD labels whose `recent_major_changes` mentions "Boxed Warning" with a date from 2020-01 to 2025-06.
  - Allowed only if **≥30 eligible events** remain after the date filter.
  - Every output line is labelled **"RMC frame, recent-skewed"**.
  - Fewer than 30 → **INCONCLUSIVE (frame)**, never KILL.

## 2. Phrase freeze (F1)
For each drawn event, one phrase is frozen before any ANDA fetch. Phrases are written to `phrases.tsv` and hashed.
- **Phrase:** ≤8 consecutive words copied from the **changed** BW text. That is the SrLC "added/revised" (underlined) BW text, or the BW text diff in the fallback.
- **Positive control:** the RLD's current SPL contains the phrase.
- **Negative control:** the phrase is **absent** from the RLD's last SPL version published before the change approval date. Version dates come from the DailyMed `/services/v2/spls/{setid}/history.json` endpoint, which was reached on 2026-12-06.
  - Access to the archived version text has not been probed. If the pre-change version cannot be retrieved at $0 without login, the event is replaced and logged as "neg-control unavailable".
- **Uniqueness control:** in the RLD's current openFDA record, the phrase appears **only** in the `boxed_warning` field and in no other field.
- Matching is case-insensitive, and whitespace and hyphens are normalised.
- If any control fails, the event is replaced by the next one in the walk (logged).

## 3. Unit and exposure (frozen; never widened after results)
- **Unit:** a labeler × event pair (labeler = `openfda.manufacturer_name[0]`).
- **Denominator (F2):** a pair exists only if the labeler has ≥1 current **ANDA-numbered** SPL for the event's drug and route.
  - NDA-numbered SPLs (the RLD itself and authorized generics) and BLA SPLs are **excluded** and logged separately in `nda_ag_log.tsv`. That log carries the same phrase check and is never pooled.
- **Exposure:** a pair is exposed if **any** of that labeler's current ANDA SPLs for the drug lacks the frozen phrase. The search runs over the full SPL JSON, all fields.

## 4. Metric and clustering (F4)
- **Primary metric:** share of exposed pairs, k/n.
- **ICC:** one-way ANOVA ICC(1) on the binary pair outcome, clusters = labeler across events. Implemented in `_lib/icc.py: anova_icc()` and unit-tested in `_lib/test_icc.py` on the montelukast peek (0.679).
- **Gate ρ:** ρ_gate = max(0.20, anova_icc). If the ICC is not estimable (fewer than 2 clusters, or no cluster with ≥2 pairs), ρ_gate = 0.20.
- **n_eff:** `_lib/icc.py: kish_neff(labeler pair counts, ρ_gate)`.
- **LB:** `_lib/icc.py: wilson_lb_at_neff(k, n, n_eff)`, Wilson 95%, z = 1.959963985.
- **Also reported:** the top-labeler share of exposed pairs, and the repackager share (definition in section 6).

## 5. Decision rule (F3; a pure function the owner implements and unit-tests before data)
```
def decide(n_pairs, k, labeler_sizes, icc_hat, frame_ok):
    if not frame_ok:            return "INCONCLUSIVE (frame)"   # RMC fallback < 30 events
    if n_pairs < 60:            return "KILL (infeasible)"      # no P2 answer
    rho = max(0.20, icc_hat if icc_hat is not None else 0.20)
    lb  = wilson_lb_at_neff(k, n_pairs, kish_neff(labeler_sizes, rho))
    return "KILL (rare)" if lb < 0.05 else "GO"
```
Only **KILL (rare)** supports the P2 answer "no flag needed". KILL (infeasible) and INCONCLUSIVE (frame) leave P2 open.

## 6. Sensitivities (all evaluated and logged, pass or fail; none gate)
- **S1:** SPL unit, with iid Wilson.
- **S2:** clusters = event (anova_icc and Kish with events as clusters).
- **S3:** repackagers excluded.
  - Repackager = labeler name containing any of: "Prepack", "Repack", "Medication Solutions", "PD-Rx", "NuCare", "Proficient Rx", "Quality Care", "Direct_Rx", "Direct Rx", "RemedyRepack", "Preferred Pharmaceuticals", "Bryant Ranch", "Aphena", "Lake Erie Medical", "St. Mary's Medical Park". This list is frozen now.
- **S4:** 365-day lag window (events approved ≤ run date − 365 d).
- **S5:** ρ = 0.10.
- **S6:** baseline, using openFDA `boxed_warning` field presence in place of the phrase. Report pair-level agreement with the phrase rule.

## 7. How it could pass for the wrong reason (artifacts and controls)
- **(a) Phrase misses from reworded labels:** handled by the F1 controls, plus a hand check of every exposed pair against a second phrase from the same changed BW text. Reported, not gating.
- **(b) Discontinued products with stale SPLs:** report the share of exposed SPLs with `effective_time` before 2021.
- **(c) openFDA indexing lag:** record openFDA `last_updated`. An exposed SPL whose DailyMed history shows a newer published version than the openFDA `effective_time` is flagged and reported. The gate uses openFDA as pulled.
- **(d) Generic-name collisions:** route and dosage form must match the RLD.
- **Strongest cheap baseline:** S6, the openFDA field presence.

## 8. Claim wording (F5; fixed now)
- **GO wording:** "In a seeded sample of N FDA Boxed Warning changes (2020–2025), X% (95% LB Y%, labeler-clustered) of generic labeler × drug pairs still lacked the change ≥180 days later: **non-conformance with the brand label, not demonstrated patient harm.**" Always report the repackager share alongside.
- **KILL (rare) wording:** "Fewer than 5% (95% LB) of generic labeler × drug pairs lacked a Boxed Warning change ≥180 days later; no concordance flag is indicated by this screen."
- No output may say "harm caused by lag". Injury causation is unestablished (*Fulgenzi* undecided; *Fullington* and *Sherman* failed on causation).

## 9. Budget and outputs
- **Budget:** ≤0.3 pt. Roughly 60–150 openFDA calls, ≤10 SrLC POSTs, and ≤60 DailyMed calls.
- **Outputs:** `scouting/b6_d1_run/` (not a wipe-prone name), holding raw files, `SHA256SUMS`, `phrases.tsv`, `walk_log.tsv`, `pairs.tsv`, `nda_ag_log.tsv`, `RESULT.md`.
- **Result logging:** print the full result JSON to a log outside any `out/` folder.
- **Pinning:** pin the new SHA256SUMS in `tools/sweep/EXPECTED_LISTS.json` at run time.
