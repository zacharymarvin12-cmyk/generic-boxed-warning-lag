"""A7 hand rulings per group (read by hand from groups_d1b.txt / adjud_aid_d1b.json; Health Systems, Dec 7 2026)."""
import json, csv
A = 'change content present in BW (brand/generic, punctuation or product-name wording variant)'
RULE = {
 'G000': ('G', 'no BW section; abuse/misuse/addiction text absent from whole SPL'),
 'G001': ('G', 'no BW section; "when pregnancy is detected, discontinue" absent from whole SPL'),
 'G002': ('A', A), 'G003': ('A', A), 'G004': ('A', A), 'G005': ('A', A), 'G007': ('A', A),
 'G006': ('G', 'superseded BW wording ("Do not administer ambrisentan to a pregnant female"); 2025 text absent'),
 'G008': ('G', 'no BW section; QTc withhold/resume text absent from whole SPL'),
 'G009': ('A', A), 'G010': ('A', A), 'G011': ('A', A), 'G012': ('A', A), 'G013': ('A', A), 'G014': ('A', A), 'G015': ('A', A), 'G016': ('A', A),
 'G017': ('SPLIT', 'no BW section; SPL with the 2020 heading text elsewhere = U, without = G'),
 'G018': ('U', 'BW heading present but no BW text (likely image); cannot tell'),
 'G019': ('G', 'superseded pre-2020 BW wording (0.75% concentration ...); 2020 heading absent. Safety message substantively present in older wording'),
 'G020': ('G', 'as G019 (Sensorcaine wording)'), 'G021': ('G', 'as G019'),
 'G022': ('G', 'BW has only the 2016 opioid part; 2021 abuse/misuse/addiction absent'),
 'G023': ('G', 'superseded "Suicidality and Antidepressant Drugs" BW; 2022 heading absent. Suicidality message present in older wording'),
 'G024': ('G', 'as G023'),
 'G025': ('SPLIT', 'no BW section; SPL with abuse/misuse/addiction text elsewhere = U, without = G'),
 'G026': ('G', 'BW has only the 2016 opioid part'), 'G027': ('G', 'as G026'),
 'G028': ('A', A + ' (", and" vs "; and")'), 'G029': ('A', A),
 'G030': ('G', 'superseded pre-2023 "Abuse and Dependence" BW; substance-use-disorder text absent'), 'G031': ('G', 'as G030'),
 'G032': ('G', 'no BW section; the Hydrea 2023 BW sentence appears only under W&P'),
 'G033': ('A', A), 'G034': ('A', A), 'G035': ('A', A + ' ("Methotrexate Injection can cause")'),
 'G036': ('G', 'no BW section; substance-use-disorder text absent'), 'G037': ('G', 'very old "Drug abuse and dependence" boxed text'), 'G038': ('G', 'as G030'),
 'G039': ('G', 'no BW section; abuse/misuse/addiction text absent'),
 'G040': ('G', 'no BW section; 2022 text absent'),
 'G041': ('G', 'superseded BW wording; "closely monitor all antidepressant-treated patients" absent'), 'G042': ('G', 'as G023-style old BW'),
 'G043': ('G', 'as G041'), 'G044': ('G', 'as G041'), 'G045': ('G', 'as G041 (highlights-only BW text)'),
}
aid = json.load(open('adjud_aid_d1b.json'))
assert set(RULE) == set(aid), set(aid) ^ set(RULE)
rows = []
for gid, g in sorted(aid.items()):
    c, note = RULE[gid]
    for s in g['spl']:
        cls = c if c != 'SPLIT' else ('U' if s['anywhere'] else 'G')
        rows.append(dict(group=gid, event=g['event'], set_id=s['set_id'], effective_time=s['eff'], probe=g['probe'], probe_in_bw=int(s['in_bw']), probe_anywhere=int(s['anywhere']), cls=cls, note=note))
with open('ADJUDICATION_d1b.tsv', 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
import collections; print(collections.Counter(r['cls'] for r in rows))
