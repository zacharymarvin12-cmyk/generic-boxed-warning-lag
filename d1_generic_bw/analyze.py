"""Primary gate (PREREG s4-s5 + A2/A4/A5) and all sensitivities S1-S6, plus post-hoc A6 (flagged, non-gating)."""
import csv, json, re, sys, collections, glob, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_lib'))
from icc import anova_icc, kish_neff, wilson_lb_at_neff
from stats import wilson
from decide import decide
import common
from textutil import norm, bw_sections_xml
REPACK = ["Prepack", "Repack", "Medication Solutions", "PD-Rx", "NuCare", "Proficient Rx", "Quality Care", "Direct_Rx", "Direct Rx", "RemedyRepack",
          "Preferred Pharmaceuticals", "Bryant Ranch", "Aphena", "Lake Erie Medical", "St. Mary's Medical Park"]
def is_repack(l): return any(k.lower() in l.lower() for k in REPACK)
P = list(csv.DictReader(open('pairs.tsv'), delimiter='\t'))
S = list(csv.DictReader(open('spl_rows.tsv'), delimiter='\t'))
W = list(csv.DictReader(open('walk_log.tsv'), delimiter='\t'))
walked = len(W); neg_unav = sum(r['reason'] == 'neg-control unavailable' for r in W); n_events = sum(r['status'] == 'kept' for r in W)
def stats_for(pairs, key='exposed', cluster='labeler', rho_override=None):
    n = len(pairs); k = sum(int(p[key]) for p in pairs)
    g = collections.defaultdict(list)
    for p in pairs: g[p[cluster]].append(int(p[key]))
    groups = list(g.values()); sizes = [len(x) for x in groups]
    try: icc = anova_icc(groups) if len(groups) >= 2 and any(len(x) >= 2 for x in groups) else None
    except ValueError: icc = None
    rho = rho_override if rho_override is not None else max(0.20, icc if icc is not None else 0.20)
    ne = kish_neff(sizes, rho) if n else 0
    lb = wilson_lb_at_neff(k, n, ne) if n else None
    return dict(n=n, k=k, p=(k / n if n else None), icc=icc, rho=rho, n_eff=ne, wilson_lb=lb, clusters=len(groups))
def top_share(pairs, key='exposed'):
    ex = [p['labeler'] for p in pairs if int(p[key])]
    if not ex: return None, None, 0.0
    c = collections.Counter(ex).most_common(1)[0]; return c[0], c[1], c[1] / len(ex)
R = {}
call, det = decide(len(P), sum(int(p['exposed']) for p in P), list(collections.Counter(p['labeler'] for p in P).values()),
                   stats_for(P)['icc'], True, neg_unavail=neg_unav, walked=walked)
R['primary'] = dict(call=call, **det, events=n_events, frame='SrLC (primary, not RMC fallback)')
R['primary_stats'] = stats_for(P)
tl = top_share(P); R['top_labeler'] = dict(labeler=tl[0], exposed_pairs=tl[1], share_of_exposed=tl[2])
ex = [p for p in P if int(p['exposed'])]
R['repackager_share_of_exposed_pairs'] = sum(is_repack(p['labeler']) for p in ex) / len(ex) if ex else None
R['repackager_share_of_all_pairs'] = sum(is_repack(p['labeler']) for p in P) / len(P)
# S1 SPL unit iid
k1 = sum(int(r['exposed']) for r in S)
R['S1_spl_iid'] = dict(n=len(S), k=k1, p=k1 / len(S), wilson=wilson(k1, len(S), z=1.959963985))
R['S2_event_clusters'] = stats_for(P, cluster='event')
R['S3_no_repackagers'] = stats_for([p for p in P if not is_repack(p['labeler'])])
R['S4_365d'] = dict(note='all events <= 2025-06-30, so >= 365 d before 2026-12-07; identical to primary', **stats_for(P))
R['S5_rho_0.10'] = stats_for(P, rho_override=0.10)
R['S6_bwfield_absent'] = stats_for(P, key='exposed_s6')
R['S6_agreement_with_phrase'] = sum(p['exposed'] == p['exposed_s6'] for p in P) / len(P)
R['A2_fullspl_match_sensitivity'] = stats_for(P, key='exposed_fullspl')
R['s7a_exposed_pairs_with_phrase2_present'] = sum(int(p['p2_present_in_exposed']) for p in ex)
R['A2_exposed_pairs_phrase_in_nonBW_field'] = sum(int(p['p1_nonbw_in_exposed']) for p in ex)
xs = [r for r in S if r['exposed'] == '1']
R['s7b_exposed_spl_effective_before_2021_share'] = sum(r['effective_time'][:8] < '20210101' for r in xs) / len(xs)
R['nda_ag_log'] = dict(n_spl=sum(1 for _ in open('nda_ag_log.tsv')) - 1)
# ---- A6 post-hoc (flagged; written after seeing data; never gates) ----
ph = {r['generic_name']: r for r in csv.DictReader(open('phrases.tsv'), delimiter='\t')}
full = common.load_rld_full(); lab = {}
for p in glob.glob('raw/ofda_cur_*.body'):
    for r in json.load(open(p))['results']: lab[r['set_id']] = r
def nopunct(s): return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', norm(s))).strip()
def bwtext(sid):
    L = lab[sid]
    if 'boxed_warning' in L: return ' '.join(L['boxed_warning'])
    f = f'raw/dm_splxml_{sid}.body'
    return ' '.join(bw_sections_xml(open(f, 'rb').read())) if os.path.exists(f) else ''
def a6_present(ev, text):
    p = nopunct(ph[ev]['phrase1']); t = nopunct(text)
    names = set()
    for r in common.rld_for_appl(full, ph[ev]['appl'], ev): names |= {nopunct(x) for x in r['openfda'].get('brand_name', [])}
    pat = re.escape(p)
    for b in sorted(names, key=len, reverse=True):
        if b: pat = pat.replace(re.escape(b), r'\w+(?: \w+){0,3}')
    gw = nopunct(ev.split()[0])
    pat = pat.replace(re.escape(gw), re.escape(gw) + r'(?: \w+){0,3}')
    return bool(re.search(pat, t))
a6 = collections.OrderedDict()
for r in S:
    k = (r['labeler'], r['event']); e = 0 if a6_present(r['event'], bwtext(r['set_id'])) else 1
    a6[k] = max(a6.get(k, 0), e)
PA6 = [dict(p, exposed_a6=a6[(p['labeler'], p['event'])]) for p in P]
R['A6a_punct_brand_insensitive'] = stats_for(PA6, key='exposed_a6')
PA6b = [p for p in PA6 if p['event'] != 'PAROXETINE']
R['A6b_plus_drop_paroxetine_RLD_mismatch'] = dict(stats_for(PA6b, key='exposed_a6'), decide=decide(len(PA6b), sum(p['exposed_a6'] for p in PA6b), list(collections.Counter(p['labeler'] for p in PA6b).values()), stats_for(PA6b, key='exposed_a6')['icc'], True, neg_unav, walked)[0])
R['A6_by_event'] = {ev: [sum(1 for p in PA6 if p['event'] == ev), sum(p['exposed'] == '1' for p in PA6 if p['event'] == ev), sum(p['exposed_a6'] for p in PA6 if p['event'] == ev)] for ev in sorted({p['event'] for p in PA6})}
with open('pairs_a6.tsv', 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(PA6[0]), delimiter='\t'); w.writeheader(); w.writerows(PA6)
json.dump(R, open('result.json', 'w'), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
print('CALL (as registered):', R['primary']['call'])
