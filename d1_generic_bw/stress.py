"""POST-HOC A6 stress rows in RESULT.md (non-gating)."""
import sys, csv, collections, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_lib'))
from icc import anova_icc, kish_neff, wilson_lb_at_neff
P = [p for p in csv.DictReader(open('pairs_a6.tsv'), delimiter='\t') if p['event'] != 'PAROXETINE']
for drop in [(), ('VENLAFAXINE HYDROCHLORIDE',), ('VENLAFAXINE HYDROCHLORIDE', 'HYDROXYUREA'), ('VENLAFAXINE HYDROCHLORIDE', 'HYDROXYUREA', 'CLONAZEPAM')]:
    g = collections.defaultdict(list)
    for p in P: g[p['labeler']].append(0 if p['event'] in drop else int(p['exposed_a6']))
    k = sum(map(sum, g.values())); ic = anova_icc(list(g.values())); ne = kish_neff([len(v) for v in g.values()], max(.2, ic))
    print(drop, k, len(P), round(k / len(P), 4), round(ic, 3), round(ne, 1), round(wilson_lb_at_neff(k, len(P), ne), 4))
