# F1 blind second coder agreement (AN-D1F1)

- Written Mon Dec  7 09:59:49 EST 2026 by Analyst (blind coder). Scripts: blind_f1/make_blind_input.py, blind_f1/f1_agreement.py.
- BLIND_INPUT_f1.tsv sha 40e01b72 and BLIND_RULINGS_f1.tsv sha 9ed9f3ea were logged (LOG.md, LOOPLOG) before the join.
- decide.py sha e1d77125 (expected e1d77125), used unchanged.

## Group-level agreement (46 groups)
- Cohen kappa (unweighted, G/A/U): **0.665**; raw agreement **0.826** (38/46).
- Confusion (mine, theirs): A/A=18, A/G=7, G/G=20, G/U=1
- Groups where their SPL classes differ within a group: 2 {'G017': ['G', 'U'], 'G025': ['G', 'U']} (group-level "theirs" uses the first sorted class; SPL-level kappa is unaffected)
- SPL-level (each exposed form-matched SPL carries its group ruling; 130 SPLs): kappa **0.630**, raw agreement 0.808.
- Pair-level classes (246 pairs, prior-sample carry-over ON (pipeline)): kappa 0.948, raw agreement 0.951, 12 pairs differ.
- Pair-level classes (246 pairs, prior-sample carry-over OFF): kappa 0.944, raw agreement 0.947, 13 pairs differ.

## Disagreements (group, event, n SPLs, mine, theirs)
- G018 | BUPIVACAINE HYDROCHLORIDE | 1 | G | U
- G019 | BUPIVACAINE HYDROCHLORIDE | 4 | A | G
- G020 | BUPIVACAINE HYDROCHLORIDE | 1 | A | G
- G021 | BUPIVACAINE HYDROCHLORIDE AND EPINEPHRINE BITARTRATE | 1 | A | G
- G041 | VENLAFAXINE HYDROCHLORIDE | 1 | A | G
- G043 | VENLAFAXINE HYDROCHLORIDE | 1 | A | G
- G044 | VENLAFAXINE HYDROCHLORIDE | 11 | A | G
- G045 | VENLAFAXINE HYDROCHLORIDE | 2 | A | G

## Lower bounds via decide.py (k = G; labeler = gate, event-clustered = R2)

| rulings | prior carry-over | pair classes | k=G | labeler LB | event LB | benzo-collapsed event LB | decide() call |
|---|---|---|---|---|---|---|---|
| mine | ON (pipeline) | {'G': 36, 'A': 46, '-': 163, 'U': 1} | 36/246 | 9.9% | 6.8% | 5.8% | GO |
| mine | OFF | {'G': 37, 'A': 46, '-': 163} | 37/246 | 10.3% | 7.1% | 6.1% | GO |
| theirs | ON (pipeline) | {'G': 42, 'A': 37, '-': 163, 'U': 4} | 42/246 | 12.0% | 9.0% | 7.8% | GO |
| theirs | OFF | {'G': 44, 'A': 36, '-': 163, 'U': 3} | 44/246 | 12.8% | 9.6% | 8.4% | GO |

Sensitivity k=G+U (labeler LB / event LB): mine/ON 10.3% / 7.2%; mine/OFF 10.3% / 7.1%; theirs/ON 13.4% / 10.4%; theirs/OFF 13.8% / 10.7%

## Verdict
- Labeler LB under my rulings (pipeline-faithful): 9.9% -> NOT below 5%.
- Without prior-sample carry-over (purely blind-coded groups): labeler LB 10.3% -> not below 5%.
- Event-clustered LB under my rulings: 6.8% (carry-over ON), 7.1% (OFF); not gating, per A7 R2.
