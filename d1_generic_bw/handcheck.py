"""Hand-check support (non-gating). Seeded sample of 30 exposed pairs (random.Random(20261207)); one exposed SPL per pair.
Prints phrase1, brand-name-wildcard match (RLD openfda.brand_name tokens -> any 1-3 words), and BW text."""
import csv, json, glob, random, re, sys
import common
from textutil import norm, bw_sections_xml
P = [p for p in csv.DictReader(open('pairs.tsv'), delimiter='\t') if p['exposed'] == '1']
S = [r for r in csv.DictReader(open('spl_rows.tsv'), delimiter='\t') if r['exposed'] == '1']
ph = {r['generic_name']: r for r in csv.DictReader(open('phrases.tsv'), delimiter='\t')}
full = common.load_rld_full(); lab = {}
for p in glob.glob('raw/ofda_cur_*.body'):
    for r in json.load(open(p))['results']: lab[r['set_id']] = r
def brands(ev):
    b = set()
    for r in common.rld_for_appl(full, ph[ev]['appl'], ev): b |= {norm(x) for x in r['openfda'].get('brand_name', [])}
    return b
def bwtext(sid):
    L = lab[sid]
    if 'boxed_warning' in L: return ' '.join(L['boxed_warning'])
    try: return ' '.join(bw_sections_xml(open(f'raw/dm_splxml_{sid}.body', 'rb').read()))
    except Exception: return ''
def brand_wild_match(ev, text):
    p = norm(ph[ev]['phrase1']); bs = brands(ev)
    if not any(b in p for b in bs): return None
    pat = re.escape(p)
    for b in sorted(bs, key=len, reverse=True): pat = pat.replace(re.escape(b), r'\S+(?: \S+){0,2}')
    return bool(re.search(pat, norm(text)))
if __name__ == '__main__':
    rng = random.Random(20261207); smp = sorted(P, key=lambda p: (p['event'], p['labeler'])); rng.shuffle(smp); smp = smp[:30]
    out = []
    for p in smp:
        s = sorted([r for r in S if r['event'] == p['event'] and r['labeler'] == p['labeler']], key=lambda r: r['set_id'])[0]
        t = bwtext(s['set_id'])
        out.append(dict(event=p['event'], labeler=p['labeler'], set_id=s['set_id'], eff=s['effective_time'], phrase1=ph[p['event']]['phrase1'], brand_wild=brand_wild_match(p['event'], t), bw=re.sub(r'\s+', ' ', t)[:450]))
    json.dump(out, open('handcheck_sample30.json', 'w'), indent=1)
    for i, o in enumerate(out): print(f"[{i}] {o['event'][:30]} | {o['labeler'][:30]} | {o['set_id'][:8]} | eff {o['eff']} | brandwild={o['brand_wild']}\n P: {o['phrase1']}\n B: {o['bw']}\n")
