# HS-D1 RESULT: generic (ANDA) labels vs the brand's Boxed Warning change, >=180 days later
Health Systems, Mon Dec 7 2026, ET. PREREG scouting/PREREG_B6_D1_GENERIC_BW_20261206.md (1ce90091) + A1-A4 (f1c4fa7c, Critic 0cbe31ab) + local AMENDMENTS.md (A5 pre-walk interpretations; A6 POST-HOC, flagged).
**Research screen only; not clinical or regulatory guidance. Non-conformance with the brand label, not demonstrated patient harm.** $0, read-only, no logins, no terms accepted.

## Call (as registered): GO  (rule: Wilson LB at Kish n_eff >= 5%, n >= 60, frame OK, A4 OK)
| item | value |
|---|---|
| Frame | FDA SrLC date search (POST, section=BW, 2020-01-01..2025-06-30); openFDA fallback NOT used |
| SrLC rows / applications | 263 / 234; 64 eligible drugs (frame_eligible.tsv 1d2970bc) |
| Walk | all 64 walked (list exhausted before 30): 29 kept, 35 replaced |
| Replacements | no BW supplement on detail page 28; no underline/no usable text 4; pos-control fail 2; **neg-control unavailable 1 (A4: 1/64, limit 1/3)** |
| Neg-control source | RLD archive 21 events, A1 ANDA-archive fallback 8 |
| n pairs (labeler x event, ANDA only) | **396** (172 labelers; 732 ANDA SPLs; 111 NDA/BLA SPLs in nda_ag_log.tsv, not pooled) |
| exposed pairs k | **152** -> **38.4%** |
| ICC (labeler) | 0.038 -> rho = 0.20 (floor) |
| Kish n_eff | 239.5 |
| Wilson 95% LB at n_eff | **32.5%** |
| Top labeler share of exposed | Zydus Lifesciences 5/152 = 3.3% |
| Repackager share | 21.1% of exposed pairs (17.2% of all pairs) |

## Sensitivities (all logged, none gate) — result.json
- S1 SPL unit iid: 238/732 = 32.5% [29.2, 36.0]
- S2 events as clusters: ICC 0.496, n_eff 33.6, LB 23.9%
- S3 repackagers excluded: 120/328 = 36.6%, LB 30.4%
- S4 365-day window: identical to primary (all events <= 2025-06-30)
- S5 rho 0.10: LB 33.0%
- S6 baseline (openFDA boxed_warning field absent): 29/396 = 7.3%, LB 4.6%; agreement with phrase rule 68.9%
- A2 full-SPL match (non-gating): 136/396 = 34.3%, LB 28.6%
- s7b exposed SPLs with effective_time < 2021: 5.5%

## Hand check (HANDCHECK.md) — the registered exposure is inflated by phrase artifacts
- Seeded 30-pair sample: **7 genuine, 20 artifact, 3 uncertain** (PPV 23%, Wilson 12-41%). Artifacts: brand names in the frozen phrase (ambrisentan, arsenic trioxide, clozapine, iohexol), punctuation (clonazepam), product-name wording (methotrexate), RLD mismatch (paroxetine event = Brisdelle).
- Genuine examples: citalopram generics with the pre-2022 "Suicidality and Antidepressant Drugs" BW; methylphenidate/dexmethylphenidate generics with the pre-2023 "Abuse and Dependence" BW; hydroxyurea generics with no BW after the 2023 Hydrea BW; clonazepam repackager SPLs with no BW at all.
- A2 non-BW hand check: 16/16 under W&P headings; none reclassified.

## POST-HOC A6 (flagged; written after seeing counts; does not change the call)
| variant | k/n | p | ICC | n_eff | LB |
|---|---|---|---|---|---|
| A6a punctuation/brand/product-name insensitive | 105/396 | 26.5% | 0.164 | 239.5 | 21.3% |
| A6b + drop PAROXETINE (RLD mismatch) | 76/366 | 20.8% | 0.168 | 229.2 | **16.0%** (decide: GO) |
| stress: A6b, venlafaxine exposures set to 0 | 54/366 | 14.8% | 0.146 | 229.2 | 10.8% |
| stress: + hydroxyurea set to 0 | 44/366 | 12.0% | 0.232 | 216.2 | 8.3% |
| stress: + clonazepam set to 0 | 35/366 | 9.6% | 0.185 | 229.2 | 6.4% |
The GO direction survives every artifact correction tried; the registered 38% point estimate does not and should not be quoted.

## Claim wording (PREREG s8, with the A6b figure as the defensible one; Critic to choose)
"In a seeded sample of 29 FDA Boxed Warning changes (2020–2025), 20.8% (95% LB 16.0%, labeler-clustered; post-hoc artifact-corrected — the registered phrase rule gave 38.4%, LB 32.5%) of generic labeler × drug pairs still lacked the change ≥180 days later: non-conformance with the brand label, not demonstrated patient harm. Repackagers were 21% of exposed pairs."

## Caveats
- A5 I1 made dosage-form matching (PREREG s7d "must match") report-only; this let the paroxetine (Brisdelle) and possibly venlafaxine (XR vs IR) collisions in. This is a deviation from s7d, made pre-data, and is the main design flaw.
- s7c (openFDA indexing lag vs DailyMed newer version) NOT run for exposed SPLs (would need ~240 DailyMed history calls); openFDA last_updated 2026-12-04 recorded.
- Event date per I3 came from SrLC detail pages, not the list date (28 drugs had no BW supplement in-window on the detail page of the lowest DrugNameID per application; other brand-name IDs of the same application were not fetched).
- Benzodiazepine-class events (alprazolam, clonazepam, lorazepam, diazepam, clobazam, chlordiazepoxide/clidinium, triazolam) share one 2021 class change: 7 of 29 events are not independent changes.
- Outputs are in d1_generic_bw/ (LI dispatch), not scouting/b6_d1_run/ (PREREG s9). icc.py from _lib/, not scouting/_lib/.
