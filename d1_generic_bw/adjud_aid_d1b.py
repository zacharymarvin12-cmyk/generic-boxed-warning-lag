"""Hand-adjudication aid (A7): per group, does the change content (probe from the SrLC underlined text) appear in the BW / anywhere?"""
import json, glob, re, os
from textutil import norm, bw_sections_xml
PROBE = {'ALPRAZOLAM': r'abuse misuse and addiction', 'CLONAZEPAM': r'abuse misuse and addiction', 'CHLORDIAZEPOXIDE HYDROCHLORIDE AND CLIDINIUM BROMIDE': r'abuse misuse and addiction',
 'TRIAZOLAM': r'abuse misuse and addiction', 'AMBRISENTAN': r'when pregnancy is detected discontinue', 'ARSENIC TRIOXIDE': r'resume at reduced dose for qtc',
 'BUPIVACAINE HYDROCHLORIDE': r'risk of cardiac arrest with use of', 'BUPIVACAINE HYDROCHLORIDE AND EPINEPHRINE BITARTRATE': r'risk of cardiac arrest with use of',
 'CITALOPRAM': r'warning suicidal thoughts and behaviors', 'DEXMETHYLPHENIDATE HYDROCHLORIDE': r'substance use disorder', 'METHYLPHENIDATE HYDROCHLORIDE': r'substance use disorder',
 'HYDROXYUREA': r'bone marrow function is markedly depressed', 'IOHEXOL': r'iodine concentrations and presentations', 'METHOTREXATE': r'embryo fetal toxicity including fetal death',
 'VENLAFAXINE HYDROCHLORIDE': r'closely monitor all antidepressant treated patients'}
recs = {}
for p in sorted(glob.glob('raw/ofda_cur_*.body')):
    for r in json.load(open(p))['results']: recs[r['set_id']] = r
def np_(s): return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', norm(s))).strip()
def bw(sid):
    L = recs[sid]
    if 'boxed_warning' in L: return ' '.join(L['boxed_warning'])
    p = f'raw/dm_splxml_{sid}.body'
    return ' '.join(bw_sections_xml(open(p, 'rb').read())) if os.path.exists(p) else ''
G = json.load(open('groups_d1b.json')); out = {}
for gid, g in sorted(G.items()):
    pr = PROBE[g['event']]; res = []
    for sid in g['set_ids']:
        b = np_(bw(sid)); a = np_(json.dumps({k: v for k, v in recs[sid].items() if k != 'openfda'}))
        m = re.search(pr, b)
        res.append(dict(set_id=sid, eff=recs[sid].get('effective_time'), in_bw=bool(m), anywhere=bool(re.search(pr, a)), bw_head=b[:160]))
    out[gid] = dict(event=g['event'], probe=pr, spl=res)
    print(gid, g['event'][:22], 'n', len(res), 'in_bw', sum(r['in_bw'] for r in res), 'anywhere', sum(r['anywhere'] for r in res), '|', res[0]['bw_head'][:120])
json.dump(out, open('adjud_aid_d1b.json', 'w'), indent=1)
