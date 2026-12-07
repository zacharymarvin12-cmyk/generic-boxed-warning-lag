"""HS-D1b gate (A7): decide() on k=G (primary) and k=G+U (sensitivity); R2 event-clustered and benzo-collapsed LBs."""
import csv, json, sys, collections, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_lib'))
from icc import anova_icc, kish_neff, wilson_lb_at_neff
from decide import decide
S = [r for r in csv.DictReader(open('spl_rows_d1b.tsv'), delimiter='\t') if r['form_ok'] == '1']
ADJ = {r['set_id']: r['cls'] for r in csv.DictReader(open('ADJUDICATION_d1b.tsv'), delimiter='\t')}
smp = json.load(open('handcheck_sample30.json'))
PRIOR_G, PRIOR_A, PRIOR_U = [0, 1, 2, 3, 8, 10, 12], [4, 5, 13, 16, 18, 21, 28, 7, 9, 14, 22, 25, 15, 20, 23, 19, 24, 26, 29, 27], [6, 11, 17]
prior = {}
for lst, c in ((PRIOR_G, 'G'), (PRIOR_A, 'A'), (PRIOR_U, 'U')):
    for i in lst: prior[(smp[i]['labeler'], smp[i]['event'])] = c
pairs = collections.OrderedDict()
for r in S:
    k = (r['labeler'], r['event']); p = pairs.setdefault(k, dict(labeler=k[0], event=k[1], n_spl=0, classes=set()))
    p['n_spl'] += 1
    if r['exposed'] == '1': p['classes'].add(ADJ[r['set_id']])
carried = 0
for k, p in pairs.items():
    c = 'G' if 'G' in p['classes'] else 'U' if 'U' in p['classes'] else 'A' if 'A' in p['classes'] else '-'
    if k in prior and c != '-':
        if prior[k] != c: carried += 1
        c = prior[k]
    p['cls'] = c; p['G'] = int(c == 'G'); p['GU'] = int(c in 'GU'); p['classes'] = '|'.join(sorted(p['classes']))
P = list(pairs.values())
with open('pairs_d1b.tsv', 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(P[0]), delimiter='\t'); w.writeheader(); w.writerows(P)
BENZO = {'ALPRAZOLAM', 'CLONAZEPAM', 'LORAZEPAM', 'DIAZEPAM', 'CLOBAZAM', 'CHLORDIAZEPOXIDE HYDROCHLORIDE AND CLIDINIUM BROMIDE', 'TRIAZOLAM'}
def st(key, cl):
    g = collections.defaultdict(list)
    for p in P: g[cl(p)].append(p[key])
    groups = list(g.values()); n = len(P); k = sum(map(sum, groups))
    icc = anova_icc(groups) if len(groups) >= 2 and any(len(x) >= 2 for x in groups) else None
    rho = max(0.20, icc if icc is not None else 0.20); ne = kish_neff([len(x) for x in groups], rho)
    return dict(n=n, k=k, clusters=len(groups), icc=icc, rho=rho, n_eff=ne, wilson_lb=wilson_lb_at_neff(k, n, ne))
W = list(csv.DictReader(open('walk_log.tsv'), delimiter='\t'))
R = dict(n_pairs=len(P), n_events_with_pairs=len({p['event'] for p in P}), spl_form_matched=len(S), prior_rulings_overriding_new=carried,
         pair_classes=collections.Counter(p['cls'] for p in P))
for key in ('G', 'GU'):
    lab = st(key, lambda p: p['labeler'])
    call, det = decide(len(P), lab['k'], list(collections.Counter(p['labeler'] for p in P).values()), lab['icc'], True, neg_unavail=sum(r['reason'] == 'neg-control unavailable' for r in W), walked=len(W))
    R[key] = dict(call=call, rule=det['rule'], labeler=lab, event_clustered=st(key, lambda p: p['event']),
                  benzo_collapsed_event_clustered=st(key, lambda p: 'BENZO_CLASS' if p['event'] in BENZO else p['event']))
R['G_by_event'] = {ev: [sum(1 for p in P if p['event'] == ev), sum(p['G'] for p in P if p['event'] == ev), sum(p['GU'] for p in P if p['event'] == ev)] for ev in sorted({p['event'] for p in P})}
json.dump(R, open('result_d1b.json', 'w'), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
