"""Step 1: RLD openFDA records for every SrLC BW application (NDA/BLA only; no ANDA labels fetched)."""
import csv, json, urllib.parse, fetch
rows = list(csv.DictReader(open('srlc_rows.tsv'), delimiter='\t'))
apps = sorted({r['appl_type'].strip() + r['appl'] for r in rows})
def url(q, extra): return 'https://api.fda.gov/drug/label.json?search=' + urllib.parse.quote(q, safe=':()+"*.') + extra
recs = {}
for i in range(0, len(apps), 20):
    batch = apps[i:i+20]; skip = 0
    while True:
        b = fetch.get(f'ofda_rld_b{i//20:02d}_s{skip}', url('openfda.application_number:(' + '+'.join(batch) + ')', f'&limit=100&skip={skip}'), allow404=True)
        if b is None: break
        j = json.loads(b)
        for r in j['results']:
            o = r.get('openfda', {})
            for a in o.get('application_number', []):
                recs.setdefault(a, []).append(dict(set_id=r.get('set_id'), id=r.get('id'), effective_time=r.get('effective_time'),
                    generic_name=o.get('generic_name', []), route=o.get('route', []), dosage_form=r.get('dosage_forms_and_strengths', [''])[0][:0] or None,
                    manufacturer=o.get('manufacturer_name', []), product_type=o.get('product_type', []), has_bw='boxed_warning' in r))
        skip += 100
        if skip >= j['meta']['results']['total']: break
json.dump(recs, open('rld_records.json', 'w'), indent=1, sort_keys=True)
print(len(apps), 'apps;', sum(a in recs for a in apps), 'found on openFDA')
