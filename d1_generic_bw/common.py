import json, glob, os, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
def ofda_url(q, extra): return 'https://api.fda.gov/drug/label.json?search=' + urllib.parse.quote(q, safe=':()+"*.') + extra
def load_rld_full():
    recs = {}
    for p in sorted(glob.glob(os.path.join(HERE, 'raw', 'ofda_rld_b*.body'))):
        for r in json.load(open(p))['results']:
            recs[r['set_id']] = r
    return recs
def rld_for_appl(full, appl, g):
    return [r for sid, r in sorted(full.items()) if appl in r.get('openfda', {}).get('application_number', []) and g in r['openfda'].get('generic_name', [])]
