"""A7 s7d: dosage forms via openFDA NDC directory (metadata only)."""
import json, glob, csv, collections
import fetch, common
recs = {}
for p in sorted(glob.glob('raw/ofda_cur_*.body')):
    for r in json.load(open(p))['results']: recs[r['set_id']] = r
full = common.load_rld_full()
ph = {r['generic_name']: r for r in csv.DictReader(open('phrases.tsv'), delimiter='\t')}
ndcs = set()
for r in list(recs.values()) + [x for ev, e in ph.items() for x in common.rld_for_appl(full, e['appl'], ev)]:
    ndcs |= set(r.get('openfda', {}).get('product_ndc', []))
ndcs = sorted(ndcs); form = {}
for i in range(0, len(ndcs), 50):
    b = ndcs[i:i+50]
    out = fetch.get(f'ofda_ndc_b{i//50:03d}', 'https://api.fda.gov/drug/ndc.json?search=product_ndc:(' + '+'.join('"%s"' % x for x in b) + ')&limit=100', allow404=True)
    if out:
        for r in json.loads(out)['results']: form[r['product_ndc']] = r.get('dosage_form', '')
json.dump(form, open('ndc_forms_d1b.json', 'w'), indent=1, sort_keys=True)
print(len(ndcs), 'ndcs;', len(form), 'resolved')
