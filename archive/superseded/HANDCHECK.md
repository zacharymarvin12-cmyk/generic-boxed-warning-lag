# HS-D1 hand check (non-gating). Research screen, not clinical guidance.
Sample: 30 exposed labeler x event pairs drawn with random.Random(20261207) (handcheck.py; text in handcheck_sample30.txt / .json). One exposed SPL per pair, BW text read by hand against the frozen phrase and the SrLC change.
Classes: G = genuinely lacks the change (old BW wording or no BW); A = artifact (change present, phrase mismatch); U = uncertain.

| # | event | labeler | class | note |
|---|---|---|---|---|
| 0 | dexmethylphenidate | Bryant Ranch Prepack | G | pre-2023 "WARNING: ABUSE AND DEPENDENCE" text |
| 1 | dexmethylphenidate | Ascend | G | same, eff 2024-07-16 |
| 2 | clonazepam | Aphena | G | no BW section; neither 2016 opioid nor 2021 abuse text anywhere in SPL |
| 3 | clonazepam | St Marys Medical Park | G | same pattern (no BW; abuse/misuse text absent) |
| 4,5,13,16,18,21,28 | paroxetine | Zydus, Bryant Ranch, Yiling, Westminster, Hawaii Repack, A-S Medication, Coupler | A | current Paxil-class BW present; phrase is Brisdelle-specific (RLD mismatch) |
| 6 | venlafaxine | Yaopharma (tablets) | U | old "Suicidality and Antidepressant Drugs" BW; IR tablet vs XR RLD (s7d) |
| 7,9,14,22,25 | clonazepam | Advagen, TruPharma, RemedyRepack, Coupler, Bryant Ranch | A | change present; ", and" vs "; and" punctuation |
| 8 | methylphenidate | XLCare | G | pre-2023 "ABUSE AND DEPENDENCE" text (eff 2021-08-18) |
| 10 | citalopram | Advanced Rx of Tennessee | G | old "Suicidality and Antidepressant Drugs" heading, 2022 change absent |
| 11 | venlafaxine | A-S Medication Solutions | U | intermediate wording; product form not confirmed |
| 12 | citalopram | Chartwell Governmental | G | old heading, eff 2026-01-13 |
| 15,20,23 | ambrisentan | Apotex, Zydus, Actavis | A | "discontinue ambrisentan" (brand name in phrase) |
| 17 | venlafaxine | Dr. Reddy's | U | old wording; IR vs XR not confirmed |
| 19,24 | arsenic trioxide | Gland, Sandoz | A | change present with generic name (brand name in phrase) |
| 26,29 | clozapine | Safecor, RemedyRepack | A | "Clozapine ODT/Clozapine initiation" (brand name in phrase) |
| 27 | methotrexate | Alembic | A | "Methotrexate Injection can cause" (product-name wording) |

Tally: G 7, A 20, U 3 of 30. Sample PPV of a registered exposure = 7/30 = 23% (Wilson 95% 12-41%); 33% if all U are genuine.
Implied genuine share of all pairs ~ 0.384 x 0.23-0.33 = 9-13% (rough; the sample is not stratified).

## A2 hand check (exposed pairs whose phrase sits in a non-BW field): 16 pairs
HYDROXYUREA 10, METHOTREXATE 3, CLONAZEPAM 1, ESTRADIOL 1, DEXTROAMPHETAMINE 1. In all 16 the phrase is found only in the openFDA `warnings_and_cautions` (15 SPLs) or `warnings` (2 SPLs) field, i.e. under the label's own "WARNINGS AND PRECAUTIONS"/"WARNINGS" heading, not under a boxed-warning heading. None is reclassified. Hydroxyurea read by hand (Golden State, Coupler, Leading Pharma): "Myelosuppression: Do not give if bone marrow function is markedly depressed" appears in section 5 only, and the SPL has no BW section, while the Hydrea RLD now carries it in a BW (genuine).

## s7a second-phrase check
0 of 152 exposed pairs contain phrase 2 in the BW (12 of 29 events have no phrase 2). Phrase 2 shares the brand/punctuation problem, so it did not catch the artifacts. Reported only.
