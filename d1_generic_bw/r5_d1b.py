"""R5 (s7c): 20 G SPLs, random.Random(20261207) from the sorted list; DailyMed history + current SPL XML; read-only, >=2 s apart."""
import csv, json, random, re
import fetch
from textutil import has, bw_sections_xml
DMB = 'https://dailymed.nlm.nih.gov/dailymed/'
P = {(p['labeler'], p['event']): p for p in csv.DictReader(open('pairs_d1b.tsv'), delimiter='\t')}
S = [r for r in csv.DictReader(open('spl_rows_d1b.tsv'), delimiter='\t') if r['form_ok'] == '1']
ADJ = {r['set_id']: r['cls'] for r in csv.DictReader(open('ADJUDICATION_d1b.tsv'), delimiter='\t')}
ph = {r['generic_name']: r['phrase1'] for r in csv.DictReader(open('phrases.tsv'), delimiter='\t')}
G = sorted([r for r in S if ADJ.get(r['set_id']) == 'G' and P[(r['labeler'], r['event'])]['cls'] == 'G'], key=lambda r: r['set_id'])
rng = random.Random(20261207); rng.shuffle(G); out = []
for r in G[:20]:
    sid = r['set_id']
    h = fetch.get(f'r5_hist_{sid}', DMB + f'services/v2/spls/{sid}/history.json?pagesize=100', allow404=True)
    if h is None: out.append(dict(set_id=sid, event=r['event'], labeler=r['labeler'], status='not on DailyMed (404)')); continue
    hist = json.loads(h)['data']['history']; top = max(hist, key=lambda x: x['spl_version'])
    x = fetch.get(f'r5_xml_{sid}', DMB + f'services/v2/spls/{sid}.xml', allow404=True)
    eff = re.search(rb'<effectiveTime value="(\d{8})', x).group(1).decode() if x else ''
    bws = bw_sections_xml(x) if x else []
    newer = eff > r['effective_time'][:8]
    inbw = any(has(ph[r['event']], b) for b in bws)
    out.append(dict(set_id=sid, event=r['event'], labeler=r['labeler'], openfda_eff=r['effective_time'], dailymed_version=top['spl_version'], dailymed_published=top['published_date'],
                    dailymed_eff=eff, newer_on_dailymed=newer, phrase_in_dailymed_bw=inbw, n_bw=len(bws), becomes_U=bool(newer and inbw)))
json.dump(out, open('r5_d1b.json', 'w'), indent=1)
for o in out: print(o)
