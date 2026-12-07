"""PREREG s3 + A2: current ANDA SPLs per kept event; exposure = phrase1 absent from BW (openFDA boxed_warning, else LOINC 34066-1).
NDA/BLA SPLs logged to nda_ag_log.tsv (same check, never pooled). Writes spl_rows.tsv and pairs.tsv."""
import csv, json, re, collections
import fetch, common
from textutil import has, bw_sections_xml
DMB = 'https://dailymed.nlm.nih.gov/dailymed/'
kept = [r for r in csv.DictReader(open('walk_log.tsv'), delimiter='\t') if r['status'] == 'kept']
full = common.load_rld_full()
def fetch_all(tag, q):
    out, skip = [], 0
    while True:
        b = fetch.get(f'{tag}_s{skip}', common.ofda_url(q, f'&limit=100&skip={skip}'), allow404=True)
        if b is None: break
        j = json.loads(b); out += j['results']; skip += 100
        if skip >= j['meta']['results']['total']: break
    return out
FORMS = ['TABLET', 'CAPSULE', 'INJECTION', 'SOLUTION', 'SUSPENSION', 'PATCH', 'GEL', 'FILM', 'CREAM', 'POWDER', 'SUPPOSITORY', 'ELIXIR', 'CONCENTRATE', 'SPRAY', 'EMULSION', 'OINTMENT', 'RING', 'INSERT', 'GRANULE']
def forms(r):
    t = ' '.join(r.get('package_label_principal_display_panel', []) + r.get('spl_product_data_elements', [])).upper()
    return {f for f in FORMS if f in t}
spl_rows = []; nda_rows = []
for ev in kept:
    g = ev['generic_name']; a = ev['appl']
    recs = common.rld_for_appl(full, a, g)
    routes = sorted({rt for x in recs for rt in x['openfda'].get('route', [])})
    rld_forms = set().union(*[forms(x) for x in recs]) if recs else set()
    tag = re.sub(r'\W+', '_', g)
    base = 'openfda.generic_name.exact:"%s"+AND+openfda.route.exact:(%s)' % (g, '+'.join('"%s"' % x for x in routes))
    labs = fetch_all('ofda_cur_' + tag, base)
    seen = set()
    for r in labs:
        if r['set_id'] in seen: continue
        seen.add(r['set_id'])
        o = r.get('openfda', {}); apps = o.get('application_number', [])
        is_anda = bool(apps) and all(x.startswith('ANDA') for x in apps)
        if 'boxed_warning' in r: bw, src = ' '.join(r['boxed_warning']), 'openfda_field'
        else:
            b = fetch.get(f"dm_splxml_{r['set_id']}", DMB + f"services/v2/spls/{r['set_id']}.xml", allow404=True)
            bw, src = (' '.join(bw_sections_xml(b)), 'loinc_34066-1') if b else ('', 'xml_404')
        nonbw = ' '.join(' '.join(map(str, v)) for k, v in r.items() if k not in ('boxed_warning', 'openfda') and isinstance(v, list))
        row = dict(event=g, appl=a, change_date=ev['change_date'], set_id=r['set_id'], labeler=(o.get('manufacturer_name') or ['UNKNOWN:' + r['set_id']])[0],
                   apps='|'.join(apps), effective_time=r.get('effective_time', ''), bw_source=src, has_bw_field=int('boxed_warning' in r),
                   p1_in_bw=int(has(ev['phrase1'], bw)), p2_in_bw=('' if not ev['phrase2'] else int(has(ev['phrase2'], bw))),
                   p1_in_nonbw=int(has(ev['phrase1'], nonbw)), p1_anywhere=int(has(ev['phrase1'], json.dumps(r, ensure_ascii=False))),
                   form_match=int(bool(forms(r) & rld_forms) or not rld_forms or not forms(r)))
        row['exposed'] = 1 - row['p1_in_bw']
        (spl_rows if is_anda else nda_rows).append(row)
cols = list(spl_rows[0])
for fn, rows in (('spl_rows.tsv', spl_rows), ('nda_ag_log.tsv', nda_rows)):
    with open(fn, 'w') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t'); w.writeheader(); w.writerows(rows)
pairs = collections.OrderedDict()
for r in spl_rows:
    k = (r['labeler'], r['event'])
    p = pairs.setdefault(k, dict(labeler=r['labeler'], event=r['event'], n_spl=0, exposed=0, exposed_s6=0, exposed_fullspl=0, p1_nonbw_in_exposed=0, p2_present_in_exposed=0, old_exposed_spl=0))
    p['n_spl'] += 1; p['exposed'] |= r['exposed']; p['exposed_s6'] |= (1 - r['has_bw_field']); p['exposed_fullspl'] |= (1 - r['p1_anywhere'])
    if r['exposed']:
        p['p1_nonbw_in_exposed'] |= r['p1_in_nonbw']; p['p2_present_in_exposed'] |= (r['p2_in_bw'] == 1)
        p['old_exposed_spl'] += int(r['effective_time'][:8] < '20210101')
with open('pairs.tsv', 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(next(iter(pairs.values()))), delimiter='\t'); w.writeheader(); w.writerows(pairs.values())
print(len(spl_rows), 'ANDA SPLs;', len(nda_rows), 'NDA/BLA/mixed SPLs;', len(pairs), 'pairs;', sum(p['exposed'] for p in pairs.values()), 'exposed pairs')
