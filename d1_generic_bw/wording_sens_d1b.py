"""Informational (not registered): G pairs that rest only on older-but-equivalent BW wording (bupivacaine/citalopram/venlafaxine groups) set to 0."""
import csv, sys, collections, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_lib'))
from icc import anova_icc, kish_neff, wilson_lb_at_neff
older = {'G019', 'G020', 'G021', 'G023', 'G024', 'G041', 'G042', 'G043', 'G044', 'G045'}
A = {r['set_id']: r for r in csv.DictReader(open('ADJUDICATION_d1b.tsv'), delimiter='\t')}
S = [r for r in csv.DictReader(open('spl_rows_d1b.tsv'), delimiter='\t') if r['form_ok'] == '1']
P = list(csv.DictReader(open('pairs_d1b.tsv'), delimiter='\t'))
for p in P:
    gs = [A[r['set_id']]['group'] for r in S if r['labeler'] == p['labeler'] and r['event'] == p['event'] and r['set_id'] in A and A[r['set_id']]['cls'] == 'G']
    p['y'] = 0 if (p['cls'] != 'G' or (gs and all(g in older for g in gs))) else 1
for name, cl in (('labeler', lambda p: p['labeler']), ('event', lambda p: p['event'])):
    g = collections.defaultdict(list)
    for p in P: g[cl(p)].append(p['y'])
    k = sum(map(sum, g.values())); icc = anova_icc(list(g.values())); ne = kish_neff([len(v) for v in g.values()], max(.2, icc))
    print(name, k, len(P), round(icc, 3), round(ne, 1), round(wilson_lb_at_neff(k, len(P), ne), 4))
