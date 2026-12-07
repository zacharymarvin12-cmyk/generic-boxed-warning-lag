"""Step 2: eligible event frame (PREREG s1). drug = RLD openfda.generic_name; route match = ANDA SPL shares >=1 route with the event RLD SPL route set [interpretation I1].
Eligibility (a): >=1 current ANDA SPL with same generic_name.exact and route (openFDA count queries; no ANDA label text fetched).
(b) montelukast / ferric carboxymaltose excluded. (c) one event per drug = latest SrLC BW supplement date in window."""
import csv, json, urllib.parse, collections, hashlib, fetch
rows = list(csv.DictReader(open('srlc_rows.tsv'), delimiter='\t'))
rld = json.load(open('rld_records.json'))
EXCL = ('MONTELUKAST', 'FERRIC CARBOXYMALTOSE')
appdate = {}
for r in rows:
    a = r['appl_type'].strip() + r['appl']
    appdate[a] = max(appdate.get(a, ''), r['supp_date'])
cand = collections.defaultdict(list); inel = []
for a, d in sorted(appdate.items()):
    if a not in rld:
        inel.append((a, d, '', '', 'RLD application not on openFDA')); continue
    combos = {(g, rt) for x in rld[a] for g in x['generic_name'] for rt in x['route']}
    if not combos: inel.append((a, d, '', '', 'RLD openFDA record lacks generic_name/route')); continue
    for g, rt in sorted(combos):
        if any(e in g.upper() for e in EXCL): inel.append((a, d, g, rt, 'excluded drug (PREREG 1b)')); continue
        cand[(g, rt)].append((d, a))
def url(q, extra): return 'https://api.fda.gov/drug/label.json?search=' + urllib.parse.quote(q, safe=':()+"*.') + extra
byroute = collections.defaultdict(list)
for g, rt in cand: byroute[rt].append(g)
anda_n = {}
for rt in sorted(byroute):
    names = sorted(set(byroute[rt]))
    for i in range(0, len(names), 15):
        q = 'openfda.application_number:ANDA*+AND+openfda.route.exact:"%s"+AND+openfda.generic_name.exact:(%s)' % (rt, '+'.join('"%s"' % n for n in names[i:i+15]))
        rid = 'ofda_anda_cnt_' + hashlib.sha1((rt + str(i)).encode()).hexdigest()[:10]
        b = fetch.get(rid, url(q, '&count=openfda.generic_name.exact&limit=1000'), allow404=True)
        if b is None: continue
        for t in json.loads(b)['results']:
            if t['term'] in names[i:i+15]: anda_n[(t['term'], rt)] = t['count']
frame = []
gcand = collections.defaultdict(list)
for (g, rt), L in cand.items():
    for d, a in L: gcand[g].append((d, a))
for g, L in sorted(gcand.items()):
    ok = []
    for d, a in set(L):
        routes = sorted({rt for x in rld[a] if g in x['generic_name'] for rt in x['route']})
        n = {rt: anda_n.get((g, rt), 0) for rt in routes}
        if any(n.values()): ok.append((d, a, routes, n))
        else: inel.append((a, d, g, '|'.join(routes), 'no current ANDA SPL same generic_name+route'))
    if not ok: continue
    ok.sort(key=lambda x: (x[0], x[1]))
    d, a, routes, n = ok[-1]
    frame.append(dict(generic_name=g, routes='|'.join(routes), event_date=d, appl=a, other_eligible_appls=';'.join(x[1] for x in ok[:-1]),
                      anda_spl_count_by_route=json.dumps(n, sort_keys=True)))
frame.sort(key=lambda x: (x['generic_name'], x['event_date']))
with open('frame_eligible.tsv', 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(frame[0]), delimiter='\t'); w.writeheader(); w.writerows(frame)
with open('frame_ineligible.tsv', 'w') as f:
    f.write('appl\tsupp_date\tgeneric_name\troute\treason\n'); [f.write('\t'.join(x) + '\n') for x in inel]
print(len(frame), 'eligible drug-route events;', len(inel), 'ineligible lines', collections.Counter(x[4] for x in inel))
