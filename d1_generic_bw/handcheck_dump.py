"""Dump BW text for a seeded sample of exposed ANDA SPLs (2 per event, random.Random(20261207)) for the hand check."""
import csv, json, glob, random, collections, re, sys
from textutil import bw_sections_xml
S = [r for r in csv.DictReader(open('spl_rows.tsv'), delimiter='\t') if r['exposed'] == '1']
ph = {r['generic_name']: r for r in csv.DictReader(open('phrases.tsv'), delimiter='\t')}
lab = {}
for p in glob.glob('raw/ofda_cur_*.body'):
    for r in json.load(open(p))['results']: lab[r['set_id']] = r
by = collections.defaultdict(list)
for r in S: by[r['event']].append(r)
rng = random.Random(20261207); out = []
for ev in sorted(by):
    smp = sorted(by[ev], key=lambda r: r['set_id']); rng.shuffle(smp)
    for r in smp[:2]:
        L = lab[r['set_id']]
        if 'boxed_warning' in L: bw = ' '.join(L['boxed_warning'])
        else:
            try: bw = ' '.join(bw_sections_xml(open(f"raw/dm_splxml_{r['set_id']}.body", 'rb').read()))
            except Exception as e: bw = f'<<no BW text: {e}>>'
        out.append(dict(event=ev, set_id=r['set_id'], labeler=r['labeler'], effective_time=r['effective_time'], phrase1=ph[ev]['phrase1'], bw=re.sub(r'\s+', ' ', bw)[:900]))
json.dump(out, open('handcheck_sample.json', 'w'), indent=1)
for o in out: print(f"## {o['event']} | {o['labeler']} | {o['set_id'][:8]} | eff {o['effective_time']}\nPHRASE: {o['phrase1']}\nBW: {o['bw']}\n")
