"""AN-D1F1 step 4: join blind rulings to ADJUDICATION_d1b.tsv; kappa; LBs under my rulings via decide.py (e1d77125, unchanged).
Mapping replicated from analyze_d1b.py (SPL class -> pair class G>U>A; prior sampled-pair carry-over; decide(k=G))."""
import csv, json, sys, os, collections, hashlib
D = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); H = os.path.join(D, 'blind_f1')
sys.path.insert(0, os.path.join(D, '..', '_lib')); sys.path.insert(0, D)
from icc import anova_icc, kish_neff, wilson_lb_at_neff
from decide import decide
mine = {r['id']: r['ruling'] for r in csv.DictReader(open(f'{H}/BLIND_RULINGS_f1.tsv'), delimiter='\t')}
groups = json.load(open(f'{D}/groups_d1b.json'))
ADJrows = list(csv.DictReader(open(f'{D}/ADJUDICATION_d1b.tsv'), delimiter='\t'))
theirs_spl = {r['set_id']: r['cls'] for r in ADJrows}
gid_of = {s: g for g, v in groups.items() for s in v['set_ids']}
# group-level 'theirs' (check constant within group)
th = collections.defaultdict(set)
for s, c in theirs_spl.items(): th[gid_of[s]].add(c)
mixed = {g: v for g, v in th.items() if len(v) > 1}
theirs = {g: sorted(v)[0] for g, v in th.items()}
assert set(theirs) == set(mine) == set(groups), (len(theirs), len(mine))
def kappa(a, b, labs='GAU'):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labs)
    return (po - pe) / (1 - pe) if pe < 1 else float('nan'), po
ids = sorted(mine)
k_g, po_g = kappa([mine[i] for i in ids], [theirs[i] for i in ids])
sp = sorted(s for s in theirs_spl if s in gid_of)
k_s, po_s = kappa([mine[gid_of[s]] for s in sp], [theirs_spl[s] for s in sp])
conf = collections.Counter((mine[i], theirs[i]) for i in ids)
dis = [(i, groups[i]['event'], len(groups[i]['set_ids']), mine[i], theirs[i]) for i in ids if mine[i] != theirs[i]]
# pipeline replication
S = [r for r in csv.DictReader(open(f'{D}/spl_rows_d1b.tsv'), delimiter='\t') if r['form_ok'] == '1']
smp = json.load(open(f'{D}/handcheck_sample30.json'))
PG, PA, PU = [0, 1, 2, 3, 8, 10, 12], [4, 5, 13, 16, 18, 21, 28, 7, 9, 14, 22, 25, 15, 20, 23, 19, 24, 26, 29, 27], [6, 11, 17]
prior = {}
for lst, c in ((PG, 'G'), (PA, 'A'), (PU, 'U')):
    for i in lst: prior[(smp[i]['labeler'], smp[i]['event'])] = c
BENZO = {'ALPRAZOLAM', 'CLONAZEPAM', 'LORAZEPAM', 'DIAZEPAM', 'CLOBAZAM', 'CHLORDIAZEPOXIDE HYDROCHLORIDE AND CLIDINIUM BROMIDE', 'TRIAZOLAM'}
def pipeline(splcls, use_prior):
    pairs = collections.OrderedDict()
    for r in S:
        k = (r['labeler'], r['event']); p = pairs.setdefault(k, dict(labeler=k[0], event=k[1], classes=set()))
        if r['exposed'] == '1': p['classes'].add(splcls(r['set_id']))
    for k, p in pairs.items():
        c = 'G' if 'G' in p['classes'] else 'U' if 'U' in p['classes'] else 'A' if 'A' in p['classes'] else '-'
        if use_prior and k in prior and c != '-': c = prior[k]
        p['cls'] = c; p['G'] = int(c == 'G'); p['GU'] = int(c in 'GU')
    P = list(pairs.values())
    def st(key, cl):
        g = collections.defaultdict(list)
        for p in P: g[cl(p)].append(p[key])
        groups_ = list(g.values()); n = len(P); k = sum(map(sum, groups_))
        icc = anova_icc(groups_) if len(groups_) >= 2 and any(len(x) >= 2 for x in groups_) else None
        rho = max(0.20, icc if icc is not None else 0.20); ne = kish_neff([len(x) for x in groups_], rho)
        return dict(n=n, k=k, clusters=len(groups_), icc=icc, rho=rho, n_eff=ne, lb=wilson_lb_at_neff(k, n, ne))
    W = list(csv.DictReader(open(f'{D}/walk_log.tsv'), delimiter='\t'))
    out = dict(pair_classes=dict(collections.Counter(p['cls'] for p in P)), P=P)
    for key in ('G', 'GU'):
        lab = st(key, lambda p: p['labeler'])
        call, det = decide(len(P), lab['k'], list(collections.Counter(p['labeler'] for p in P).values()), lab['icc'], True,
                           neg_unavail=sum(r['reason'] == 'neg-control unavailable' for r in W), walked=len(W))
        out[key] = dict(call=call, labeler=lab, event=st(key, lambda p: p['event']), benzo=st(key, lambda p: 'BENZO' if p['event'] in BENZO else p['event']))
    return out
res = {}
RES={g:'G' for g in ['G018','G019','G020','G021','G041','G043','G044','G045']}
for name, f in (('mine', lambda s: mine[gid_of[s]]), ('theirs', lambda s: theirs_spl[s]), ('resolved', lambda s: RES.get(gid_of[s], theirs_spl[s]))):
    for up in (True, False): res[(name, up)] = pipeline(f, up)
pc = {}
for up in (True, False):
    a = {(p['labeler'], p['event']): p['cls'] for p in res[('mine', up)]['P']}; b = {(p['labeler'], p['event']): p['cls'] for p in res[('theirs', up)]['P']}
    ks = sorted(a); kk, pp = kappa([a[k] for k in ks], [b[k] for k in ks])
    pc[up] = (len(ks), kk, pp, sum(a[k] != b[k] for k in ks))
def fmt(x): return f'{x:.4f}' if isinstance(x, float) else str(x)
L = []
L.append('# F1 blind second coder agreement (AN-D1F1)\n')
L.append(f'- Written {os.popen("TZ=America/New_York date").read().strip()} by Analyst (blind coder). Scripts: blind_f1/make_blind_input.py, blind_f1/f1_agreement.py.')
L.append(f'- BLIND_INPUT_f1.tsv sha 40e01b72 and BLIND_RULINGS_f1.tsv sha {hashlib.sha256(open(f"{H}/BLIND_RULINGS_f1.tsv","rb").read()).hexdigest()[:8]} were logged (LOG.md, LOOPLOG) before the join.')
L.append(f'- decide.py sha {hashlib.sha256(open(f"{D}/decide.py","rb").read()).hexdigest()[:8]} (expected e1d77125), used unchanged.\n')
L.append(f'## Group-level agreement (46 groups)\n- Cohen kappa (unweighted, G/A/U): **{k_g:.3f}**; raw agreement **{po_g:.3f}** ({round(po_g*46)}/46).')
L.append(f'- Confusion (mine, theirs): ' + ', '.join(f'{a}/{b}={n}' for (a, b), n in sorted(conf.items())))
L.append(f'- Groups where their SPL classes differ within a group: {len(mixed)} ' + str({g: sorted(v) for g, v in mixed.items()}) + ' (group-level "theirs" uses the first sorted class; SPL-level kappa is unaffected)')
L.append(f'- SPL-level (each exposed form-matched SPL carries its group ruling; {len(sp)} SPLs): kappa **{k_s:.3f}**, raw agreement {po_s:.3f}.')
for up in (True, False):
    n, kk, pp, nd = pc[up]; L.append(f'- Pair-level classes ({n} pairs, prior-sample carry-over {"ON (pipeline)" if up else "OFF"}): kappa {kk:.3f}, raw agreement {pp:.3f}, {nd} pairs differ.')
L.append('\n## Disagreements (group, event, n SPLs, mine, theirs)')
for d in dis: L.append('- ' + ' | '.join(map(str, d)))
if not dis: L.append('- none')
L.append('\n## Lower bounds via decide.py (k = G; labeler = gate, event-clustered = R2)\n')
L.append('| rulings | prior carry-over | pair classes | k=G | labeler LB | event LB | benzo-collapsed event LB | decide() call |\n|---|---|---|---|---|---|---|---|')
for (name, up), r in res.items():
    L.append(f'| {name} | {"ON (pipeline)" if up else "OFF"} | {r["pair_classes"]} | {r["G"]["labeler"]["k"]}/{r["G"]["labeler"]["n"]} | {100*r["G"]["labeler"]["lb"]:.1f}% | {100*r["G"]["event"]["lb"]:.1f}% | {100*r["G"]["benzo"]["lb"]:.1f}% | {r["G"]["call"]} |')
L.append('\nSensitivity k=G+U (labeler LB / event LB): ' + '; '.join(f'{name}/{"ON" if up else "OFF"} {100*r["GU"]["labeler"]["lb"]:.1f}% / {100*r["GU"]["event"]["lb"]:.1f}%' for (name, up), r in res.items()))
m = res[('mine', True)]
L.append(f'\n## Verdict\n- Labeler LB under my rulings (pipeline-faithful): {100*m["G"]["labeler"]["lb"]:.1f}% -> {"BELOW 5%: call reverts to INCONCLUSIVE (measurement)" if m["G"]["labeler"]["lb"] < 0.05 else "NOT below 5%"}.')
m2 = res[('mine', False)]
L.append(f'- Without prior-sample carry-over (purely blind-coded groups): labeler LB {100*m2["G"]["labeler"]["lb"]:.1f}% -> {"BELOW 5%" if m2["G"]["labeler"]["lb"] < 0.05 else "not below 5%"}.')
L.append('- Event-clustered LB under my rulings: ' + f'{100*m["G"]["event"]["lb"]:.1f}% (carry-over ON), {100*m2["G"]["event"]["lb"]:.1f}% (OFF); not gating, per A7 R2.')
open(os.path.join(H, 'RESOLVED_REPLAY.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))

for up in (True,False):
    r=res[('resolved',up)]
    print('RESOLVED carry', up, r['pair_classes'], 'call', r['G']['call'])
    for key in ('G','GU'):
        x=r[key]; print(' ',key, 'k',x['labeler']['k'],'/',x['labeler']['n'], 'lab LB %.4f icc %s neff %.1f'%(x['labeler']['lb'],x['labeler']['icc'],x['labeler']['n_eff']), 'ev LB %.4f neff %.1f'%(x['event']['lb'],x['event']['n_eff']), 'benzo LB %.4f'%x['benzo']['lb'], x['call'])
    d=[(p['labeler'],p['cls']) for p in r['P'] if p['event'].startswith('BUPIVACAINE') and p['cls']!='-']
    print('  bupi pairs',d)

print('=== CR-D1P checks')
import collections as C
OLD={'G018','G019','G020','G021','G023','G024','G041','G042','G043','G044','G045'}
for name in ('theirs','resolved'):
    r=res[(name,True)]; P=r['P']
    fn=(lambda s: theirs_spl[s]) if name=='theirs' else (lambda s: RES.get(gid_of[s], theirs_spl[s]))
    print(name,'GU LB exact', repr(r['GU']['labeler']['lb']), 'G LB', repr(r['G']['labeler']['lb']))
    ev=C.Counter(p['event'] for p in P if p['cls']=='G'); print(' top events', ev.most_common(6), 'n events w/ G', len(ev))
    # wording-only: G pair whose exposed G SPLs are all in OLD groups
    wo=[]
    for p in P:
        if p['cls']!='G': continue
        gs=[gid_of[r_['set_id']] for r_ in S if (r_['labeler'],r_['event'])==(p['labeler'],p['event']) and r_['exposed']=='1' and r_['set_id'] in gid_of and fn(r_['set_id'])=='G']
        if gs and all(g in OLD for g in gs): wo.append((p['labeler'][:25],p['event'][:20]))
    print(' wording-only G pairs', len(wo), C.Counter(e for _,e in wo))
    # prior overrides
    for p in P:
        k=(p['labeler'],p['event'])
        if k in prior:
            cls=set(fn(r_['set_id']) for r_ in S if (r_['labeler'],r_['event'])==k and r_['exposed']=='1' and r_['set_id'] in gid_of)
            gc='G' if 'G' in cls else 'U' if 'U' in cls else 'A' if 'A' in cls else '-'
            if gc!=p['cls'] and gc!='-': print(' override',k,'group',gc,'kept prior',p['cls'])
print('=== D1P2')
for up in (True,False):
    r=res[('resolved',up)]; P=r['P']
    print(up, {k:(round(100*r[k]['labeler']['lb'],3),round(100*r[k]['event']['lb'],3),round(100*r[k]['benzo']['lb'],3)) for k in ('G','GU')})
    print(' ', sorted(C.Counter(p['event'] for p in P if p['cls']=='G').items(), key=lambda x:-x[1])[:6])
    print('  bupi+epi', [(p['labeler'],p['cls']) for p in P if 'EPINEPHRINE' in p['event'] and p['cls']!='-'])
# fragility rescoring after resolution: wording-only G -> A
r=res[('resolved',True)]; P=[dict(p) for p in r['P']]
fn=lambda s: RES.get(gid_of[s], theirs_spl[s])
for p in P:
    if p['cls']!='G': continue
    gs=[gid_of[x['set_id']] for x in S if (x['labeler'],x['event'])==(p['labeler'],p['event']) and x['exposed']=='1' and x['set_id'] in gid_of and fn(x['set_id'])=='G']
    if gs and all(g in OLD for g in gs): p['cls']='A'; p['G']=0
def lb(cl):
    g=C.defaultdict(list)
    for p in P: g[cl(p)].append(p['G'])
    gr=list(g.values()); icc=anova_icc(gr); rho=max(0.2,icc); ne=kish_neff([len(x) for x in gr],rho)
    return round(100*wilson_lb_at_neff(sum(map(sum,gr)),len(P),ne),2)
print('fragility resolved k',sum(p['G'] for p in P),'lab',lb(lambda p:p['labeler']),'ev',lb(lambda p:p['event']))
print('=== D1P3')
r=res[('resolved',True)]
for p in r['P']:
    if p['cls']=='G' and p['event'].startswith(('BUPIVACAINE','VENLAFAXINE','CITALOPRAM')):
        k=(p['labeler'],p['event'])
        print(p['event'][:40], '|', p['labeler'][:40], '|', sorted(set((gid_of[x['set_id']],fn(x['set_id'])) for x in S if (x['labeler'],x['event'])==k and x['exposed']=='1' and x['set_id'] in gid_of)), 'prior' if k in prior else '')
