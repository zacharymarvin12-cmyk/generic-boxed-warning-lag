"""A7: apply s7d form match, list exposed SPL groups for hand adjudication."""
import json, glob, csv, collections, re, os
import common
from textutil import norm, bw_sections_xml
QUAL = [', FILM COATED', ', COATED', ', SUGAR COATED', ', GELATIN COATED', ', LIQUID FILLED']
def nform(f):
    f = (f or '').upper().strip()
    for q in QUAL: f = f.replace(q, '')
    if f.startswith('INJECTION') or f.startswith('INJECTABLE'): return 'INJECTION'
    return None if (not f or f == 'KIT') else f
F = json.load(open('ndc_forms_d1b.json'))
recs = {}
for p in sorted(glob.glob('raw/ofda_cur_*.body')):
    for r in json.load(open(p))['results']: recs[r['set_id']] = r
full = common.load_rld_full()
ph = {r['generic_name']: r for r in csv.DictReader(open('phrases.tsv'), delimiter='\t')}
def forms(r): return {nform(F.get(n)) for n in r.get('openfda', {}).get('product_ndc', [])} - {None}
rldf = {ev: set().union(*[forms(x) for x in common.rld_for_appl(full, e['appl'], ev)]) for ev, e in ph.items()}
S = list(csv.DictReader(open('spl_rows.tsv'), delimiter='\t'))
out = []; unres = 0
for r in S:
    fs = forms(recs[r['set_id']])
    if not fs: unres += 1; r['form_d1b'] = 'UNRESOLVED'; r['form_ok'] = 0
    else: r['form_d1b'] = '|'.join(sorted(fs)); r['form_ok'] = int(bool(fs & rldf[r['event']]))
    out.append(r)
with open('spl_rows_d1b.tsv', 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), delimiter='\t'); w.writeheader(); w.writerows(out)
json.dump({k: sorted(v) for k, v in rldf.items()}, open('rld_forms_d1b.json', 'w'), indent=1)
def bwtext(sid):
    L = recs[sid]
    if 'boxed_warning' in L: return ' '.join(L['boxed_warning'])
    p = f'raw/dm_splxml_{sid}.body'
    return ' '.join(bw_sections_xml(open(p, 'rb').read())) if os.path.exists(p) else ''
M = [r for r in out if r['form_ok']]
grp = collections.defaultdict(list)
for r in M:
    if r['exposed'] == '1':
        t = norm(bwtext(r['set_id'])); key = t[:200] if t.strip() else 'NO BW'
        grp[(r['event'], key)].append(r['set_id'])
with open('groups_d1b.txt', 'w') as f:
    for i, ((ev, key), sids) in enumerate(sorted(grp.items())):
        f.write(f"G{i:03d}\t{ev}\t{len(sids)}\t{','.join(s[:8] for s in sids)}\n  PHRASE: {ph[ev]['phrase1']}\n  RLDFORM: {sorted(rldf[ev])}\n  KEY: {key}\n\n")
json.dump({f'G{i:03d}': dict(event=ev, key=key, set_ids=sids) for i, ((ev, key), sids) in enumerate(sorted(grp.items()))}, open('groups_d1b.json', 'w'), indent=1)
pairs = collections.Counter((r['labeler'], r['event']) for r in M)
print('form-unresolved SPLs', unres, '| form-matched SPLs', len(M), 'of', len(S), '| pairs', len(pairs), '| exposed SPLs', sum(r['exposed'] == '1' for r in M), '| groups', len(grp))
for ev in sorted(rldf): print(ev[:30], sorted(rldf[ev]), sum(1 for r in M if r['event']==ev), sum(1 for r in S if r['event']==ev))
