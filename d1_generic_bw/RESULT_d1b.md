# HS-D1b RESULT: A7 re-measurement (s7d restored + full hand adjudication)
Health Systems, Mon Dec 7 2026, ET. Governs: PREREG 1ce90091 + A1-A4 f1c4fa7c + AMENDMENTS.md A7 (pre-registered at 09:33 ET; sha f3d8248c logged in LOOPLOG before any new text or NDC metadata was read). Critic ruling CR-D1 e85b4b90.
**Research screen only; not clinical or regulatory guidance. It measures non-conformance with the brand label, not patient harm.** $0, read-only, no logins, no terms accepted.
The D1 record stays **INCONCLUSIVE (measurement)** per the CR-D1 override. D1 files are unchanged; this pass writes *_d1b files only.

## Gate (decide(), unchanged rule): GO. Rule fired: Wilson LB at labeler-Kish n_eff >= 5% (n >= 60, frame OK, A4 1/64)
| | primary k = G | sensitivity k = G+U |
|---|---|---|
| n pairs (form-matched ANDA labeler x event) | 246 (25 events with pairs, 128 labelers, 443 SPLs) | 246 |
| k | 42 | 46 |
| labeler ICC / rho / n_eff | 0.281 / 0.281 / 156.8 | 0.255 / 0.255 / 162.3 |
| **Wilson LB, labeler-clustered (gate)** | **12.0%** | **13.4%** |
| R2: event-clustered (25 clusters) ICC / n_eff / LB | 0.232 / 48.3 / **9.0%** | 0.216 / 51.1 / 10.4% |
| R2: benzo class collapsed (20 clusters) ICC / n_eff / LB | 0.247 / 32.1 / **7.8%** | 0.228 / 34.5 / 9.1% |
| decide() | GO | GO |

- Pair classes: G 42, A 37, U 4, not exposed 163. SPL rulings: G 80, A 46, U 4 (46 groups, ADJUDICATION_d1b.tsv). Two prior 30-sample pair rulings differed from the new group rulings; per A7 the prior rulings were kept.
- G pairs by event: hydroxyurea 10, venlafaxine 8, clonazepam 6, methylphenidate 4, bupivacaine 3, ambrisentan 2, citalopram 2, dexmethylphenidate 2, alprazolam 1, arsenic trioxide 1, bupivacaine+epinephrine 1, chlordiazepoxide+clidinium 1, triazolam 1. That is 13 of 29 events; 4 events account for 28/42.
- s7d effect: 289 of 732 ANDA SPLs failed the form match. Clozapine (Versacloz suspension), clobazam (Sympazan film), estradiol (Evamist spray) and diclofenac+misoprostol lost all pairs; paroxetine (Brisdelle) kept 1 pair.
- **Informational, not registered:** 12 of the 42 G pairs rest only on superseded wording that still carries the same safety message (bupivacaine pre-2020 text, citalopram/venlafaxine older suicidality BW). Counting those as A gives 30/246, labeler LB 8.1%, but **event-clustered LB 4.8% (< 5%)**. So the result rests on few independent changes and on how "superseded wording" is scored.

## R5 (s7c spot check): 20 G SPLs (seeded), DailyMed current version
20/20 are on DailyMed. 0/20 have a newer DailyMed version than openFDA's effective_time; 0/20 contain phrase 1 in the current DailyMed BW. No G becomes U. (r5_d1b.json, 40 GETs, >=2 s apart.)

## R4 frame disclosure
64 drugs walked, 29 kept, 35 replaced:
- 28 had no in-window BW supplement on the detail page. Only the lowest DrugNameID per application was fetched, so changes listed under other brand-name IDs may have been missed.
- 3 had no underline; 1 had no usable changed BW text.
- 2 failed the positive control; 1 had the negative control unavailable.
29 is below the 30 target; that is allowed because the list ran out. The 28 were not re-checked on other DrugNameIDs (optional in CR-D1; not done, to stay within cap).

## Claim wording (proposed for Critic Stage 2)
"In 29 FDA Boxed Warning changes (2020–2025), hand adjudication of form-matched generic (ANDA) labels found that 42 of 246 labeler × drug pairs still carried superseded or missing Boxed Warning text ≥180 days later (95% LB 12.0% labeler-clustered; 9.0% event-clustered; 7.8% with the 2021 benzodiazepine class change counted once). The signal is concentrated in 4 drugs (hydroxyurea, venlafaxine, clonazepam, methylphenidate). Repackagers (frozen s6 list) are 11 of the 42 G pairs. This is non-conformance with the brand label, not demonstrated patient harm."

## Caveats
- The adjudicator was the analyst (single reader, unblinded). Content probes are in adjud_aid_d1b.py.
- "Superseded wording = G" follows the A7 definition. See the informational row above for how sensitive the result is to it.
- Dosage-form data come from the openFDA NDC directory. SPL forms all resolved (0 unresolved).
- Time errata E1–E3 are in AMENDMENTS.md A7.
