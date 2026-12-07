"""AN-D1F1 blind second coder input. Reads groups_d1b.json (46 groups), phrases.tsv, raw label files.
Does NOT read ADJUDICATION_d1b.tsv, spl_rows*.tsv (p1_in_bw columns), PROBES, HANDCHECK or result files.
Writes BLIND_INPUT_f1.tsv; prints only row/column counts."""
import json, glob, csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(HERE)
sys.path.insert(0, D)
import common
from textutil import norm, bw_sections_xml
recs = {}
for p in sorted(glob.glob(os.path.join(D, 'raw', 'ofda_cur_*.body'))):
    for r in json.load(open(p))['results']: recs[r['set_id']] = r
full = common.load_rld_full()
ph = {r['generic_name']: r for r in csv.DictReader(open(os.path.join(D, 'phrases.tsv')), delimiter='\t')}
groups = json.load(open(os.path.join(D, 'groups_d1b.json')))
def bwtext(sid):
    L = recs[sid]
    if 'boxed_warning' in L: return ' '.join(L['boxed_warning'])
    p = os.path.join(D, 'raw', f'dm_splxml_{sid}.body')
    return ' '.join(bw_sections_xml(open(p, 'rb').read())) if os.path.exists(p) else ''
def context(sid, phrase, w=300):
    """where (any field) phrase1 occurs in the generic label, +-w chars; own computation"""
    out = []
    for k, v in recs[sid].items():
        if k in ('openfda', 'set_id', 'id', 'effective_time', 'version') : continue
        t = norm(' '.join(v) if isinstance(v, list) else str(v))
        i = t.find(norm(phrase))
        if i >= 0: out.append(f'[{k}] ...' + t[max(0, i-w):i+len(norm(phrase))+w] + '...')
    return ' || '.join(out) if out else 'PHRASE NOT IN ANY OPENFDA FIELD'
rows = []
for gid, g in sorted(groups.items()):
    ev = g['event']; e = ph[ev]; sids = sorted(g['set_ids'])
    brand = []
    for r in common.rld_for_appl(full, e['appl'], ev):
        t = norm(' '.join(r.get('boxed_warning', [])))
        if t and t not in brand: brand.append(t)
    texts = [norm(bwtext(s)) for s in sids]
    nobw = g['key'] == 'NO BW'
    rows.append(dict(group=gid, event=ev, n_spl=len(sids), set_ids=','.join(s[:8] for s in sids),
        change_phrase1=e['phrase1'], change_phrase2=e['phrase2'],
        brand_current_bw=' || '.join(brand) if brand else 'NO BW TEXT FOUND FOR RLD',
        generic_bw=(texts[0] if not nobw else 'NO BW'),
        n_distinct_generic_bw=len(set(texts)),
        generic_phrase_context=(context(sids[0], e['phrase1']) if nobw else '')))
with open(os.path.join(HERE, 'BLIND_INPUT_f1.tsv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
print('rows', len(rows), 'cols', len(rows[0]))
