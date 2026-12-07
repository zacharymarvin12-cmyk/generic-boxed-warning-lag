"""PREREG s1-s2 walk with A1/A4 and local A5 (I3-I6). Fetches SrLC detail (GET), RLD records (already on disk),
DailyMed history/drugInfo/archival zips. No current ANDA label is fetched here."""
import csv, json, re, html, datetime, sys
import fetch, common
from textutil import norm, has, strip_ends, tokens, bw_sections_xml, all_text_xml, xml_from_zip
W0, W1 = '2020-01-01', '2025-06-30'
fr = {r['generic_name']: r for r in csv.DictReader(open('frame_eligible.tsv'), delimiter='\t')}
order = [l.strip() for l in open('draw_order.txt') if l.strip()]
srlc = list(csv.DictReader(open('srlc_rows.tsv'), delimiter='\t'))
full = common.load_rld_full()
DMB = 'https://dailymed.nlm.nih.gov/dailymed/'
def did_for(appl):
    ids = sorted(int(r['drugnameid']) for r in srlc if r['appl_type'].strip() + r['appl'] == appl)
    return ids[0]
def supplements(h):
    parts = re.split(r'<h3 class="background_text accordion-header[^>]*>', h)[1:]
    out = []
    for p in parts:
        m = re.match(r'\s*(\d\d)/(\d\d)/(\d{4})</a>\s*<small>\((SUPPL-\d+)\)', p)
        if not m: continue
        date = f"{m.group(3)}-{m.group(1)}-{m.group(2)}"
        secs = {}
        for sm in re.finditer(r'<h4>(.*?)</h4>(.*?)(?=<h4>|$)', p, re.S):
            name = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', sm.group(1))).strip()
            secs[name] = secs.get(name, '') + sm.group(2)
        out.append((date, m.group(4), secs))
    return out
def bw_key(secs):
    return [k for k in secs if 'boxed warning' in k.lower() or k.strip().upper() in ('BW', 'BOXED WARNING')]
def runs(bw_html):
    s = re.sub(r'<\s*u\s*>', '\x01', bw_html, flags=re.I); s = re.sub(r'<\s*/\s*u\s*>', '\x02', s, flags=re.I)
    s = re.sub(r'<[^>]+>', ' ', s); s = html.unescape(s)
    segs, cur, inside = [], '', False
    for ch in s:
        if ch == '\x01': inside = True; continue
        if ch == '\x02': inside = False; segs.append(cur); cur = ''; continue
        if inside: cur += ch
    merged = []
    # merge runs whose gap in the plain text is only whitespace/punctuation
    pieces = re.split('(\x01|\x02)', s); txt = []; flag = False; buf = []
    out_runs = []; gap = ''
    for pc in pieces:
        if pc == '\x01': flag = True; continue
        if pc == '\x02': flag = False; continue
        if flag:
            if out_runs and not re.search(r'\w', gap): out_runs[-1] += ' ' + pc
            else: out_runs.append(pc)
            gap = ''
        else: gap += pc
    return [tokens(r) for r in out_runs if tokens(r)]
def body_tokens(bw_html):
    s = re.sub(r'<i>.*?</i>', ' ', bw_html, flags=re.S | re.I)
    s = re.sub(r'<[^>]+>', ' ', s)
    return [t for t in tokens(s) if t not in ('…', '...')]
def phrases(bw_html):
    R = runs(bw_html); src = 'underlined'
    long = [r for r in R if len(r) >= 8]
    if long:
        p1 = long[0][:8]; last = long[-1]
        if last is not long[0] or len(last) >= 16: p2 = last[-8:] if (last is not long[0] or len(last) >= 16) else None
        else: p2 = None
        if p2 is not None and last is long[0] and len(last) < 16: p2 = None
    else:
        mid = [r for r in R if 4 <= len(r) <= 7]
        if mid: p1 = max(mid, key=len); p2 = None
        elif not R:
            bt = body_tokens(bw_html); src = 'no underline'
            p1 = bt[:8] if len(bt) >= 4 else None; p2 = bt[8:16] if len(bt) >= 16 else None
        else: return None, None, 'no usable changed BW text'
    f = lambda t: strip_ends(' '.join(t)) if t else None
    return f(p1), f(p2), src
def pdate(s):
    return datetime.datetime.strptime(re.sub(r'\s+', ' ', s.strip()), '%b %d, %Y').date().isoformat()
def archives(setid):
    h = fetch.get(f'dm_druginfo_{setid}', DMB + f'drugInfo.cfm?setid={setid}').decode('utf-8', 'replace')
    i = h.find('id="modal-label-archives"'); t = h[i:h.find('</table>', i)]
    out = []
    for m in re.finditer(r'<tr>\s*<td>([A-Z][a-z]{2} \d{1,2}, \d{4})</td>\s*<td>\s*(\d+)(.*?)</td>.*?archive_id=(\d+)', t, re.S):
        out.append(dict(published=pdate(m.group(1)), version=int(m.group(2)), current='current' in m.group(3), archive_id=m.group(4)))
    return out
def history(setid):
    b = fetch.get(f'dm_hist_{setid}', DMB + f'services/v2/spls/{setid}/history.json?pagesize=100')
    return [dict(version=x['spl_version'], published=pdate(x['published_date'])) for x in json.loads(b)['data']['history']]
def neg_check(setid, change_date, phrase):
    """Returns (status, detail): status in pass/fail/unavailable."""
    hist = history(setid); arch = archives(setid)
    first_pub = min([x['published'] for x in hist] or ['?'])
    pre = sorted([x for x in hist if x['published'] < change_date], key=lambda x: x['version'])
    if not pre: return 'unavailable', dict(setid=setid, first_published=first_pub, setid_starts_after_change=first_pub >= change_date)
    v = pre[-1]; a = [x for x in arch if x['version'] == v['version']]
    if not a: return 'unavailable', dict(setid=setid, first_published=first_pub, note=f"version {v['version']} has no archive_id")
    z = fetch.get(f"dm_arch_{a[0]['archive_id']}", DMB + f"getArchivalFile.cfm?archive_id={a[0]['archive_id']}")
    x = xml_from_zip(z); bws = bw_sections_xml(x)
    inbw = any(has(phrase, s) for s in bws)
    return ('fail' if inbw else 'pass'), dict(setid=setid, version=v['version'], published=v['published'], archive_id=a[0]['archive_id'],
            n_bw_sections=len(bws), phrase_anywhere_in_prechange=has(phrase, all_text_xml(x)), first_published=first_pub)
def rld_bw_text(r):
    if 'boxed_warning' in r: return ' '.join(r['boxed_warning']), 'openfda_field'
    b = fetch.get(f"dm_splxml_{r['set_id']}", DMB + f"services/v2/spls/{r['set_id']}.xml")
    return ' '.join(bw_sections_xml(b)), 'loinc_34066-1'
def walk():
    log = []; kept = 0
    for idx, g in enumerate(order):
        if kept >= 30: break
        ev = fr[g]; appls = [ev['appl']] + [a for a in ev['other_eligible_appls'].split(';') if a]
        row = dict(idx=idx, generic_name=g)
        bws = []
        for a in sorted(set(appls)):
            d = did_for(a)
            h = fetch.get(f'srlc_detail_{d}', f'https://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/index.cfm?event=searchdetail.page&DrugNameID={d}').decode('utf-8', 'replace')
            for date, sup, secs in supplements(h):
                ks = bw_key(secs)
                if ks and W0 <= date <= W1: bws.append((date, a, sup, ''.join(secs[k] for k in ks)))
        if not bws:
            row.update(status='replaced', reason='no BW supplement on detail page'); log.append(row); continue
        date, a, sup, bwh = max(bws, key=lambda x: (x[0], x[1]))
        row.update(appl=a, suppl=sup, change_date=date)
        p1, p2, src = phrases(bwh); row.update(phrase1=p1, phrase2=p2, phrase_src=src)
        if not p1: row.update(status='replaced', reason=src); log.append(row); continue
        recs = common.rld_for_appl(full, a, g); pos = None
        for r in recs:
            t, how = rld_bw_text(r)
            if has(p1, t): pos = (r, how); break
        row['rld_setids'] = ';'.join(r['set_id'] for r in recs)
        if not pos:
            row.update(status='replaced', reason='pos-control fail (phrase not in current RLD BW)'); log.append(row); continue
        r, how = pos
        row.update(rld_setid=r['set_id'], pos_source=how, rld_routes='|'.join(r['openfda'].get('route', [])))
        other = [k for k, v in r.items() if k not in ('boxed_warning', 'openfda', 'set_id', 'id', 'version', 'effective_time') and isinstance(v, list) and has(p1, ' '.join(map(str, v)))]
        row['uniqueness_other_fields'] = '|'.join(other)
        st, det = neg_check(r['set_id'], date, p1); row.update(neg_source='RLD', neg_status=st, neg_detail=json.dumps(det))
        row['rld_setid_starts_after_change'] = det.get('setid_starts_after_change', False)
        if st == 'unavailable':
            routes = sorted({rt for x in recs for rt in x['openfda'].get('route', [])})
            q = 'openfda.application_number:ANDA*+AND+openfda.generic_name.exact:"%s"+AND+openfda.route.exact:(%s)' % (g, '+'.join('"%s"' % x for x in routes))
            b = fetch.get('ofda_anda_setids_' + re.sub(r'\W+', '_', g), common.ofda_url(q, '&count=set_id&limit=1000'), allow404=True)
            sids = sorted(t['term'] for t in json.loads(b)['results']) if b else []
            tried = []
            for sid in sids[:3]:
                st2, det2 = neg_check(sid, date, p1); tried.append(dict(det2, status=st2))
                if st2 != 'unavailable': st, det = st2, det2; break
            row.update(neg_source='ANDA fallback' if st != 'unavailable' else 'none', neg_status=st, neg_fallback=json.dumps(tried))
        if st == 'unavailable':
            row.update(status='replaced', reason='neg-control unavailable'); log.append(row); continue
        if st == 'fail':
            row.update(status='replaced', reason='neg-control fail (phrase already in pre-change BW)'); log.append(row); continue
        row.update(status='kept'); kept += 1; log.append(row)
    return log
if __name__ == '__main__':
    log = walk()
    cols = ['idx', 'generic_name', 'status', 'reason', 'appl', 'suppl', 'change_date', 'phrase1', 'phrase2', 'phrase_src', 'rld_setids', 'rld_setid', 'pos_source', 'rld_routes',
            'uniqueness_other_fields', 'neg_source', 'neg_status', 'rld_setid_starts_after_change', 'neg_detail', 'neg_fallback']
    with open('walk_log.tsv', 'w') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', extrasaction='ignore'); w.writeheader(); w.writerows(log)
    with open('phrases.tsv', 'w') as f:
        f.write('generic_name\tappl\tsuppl\tchange_date\tphrase1\tphrase2\tphrase_src\n')
        for r in log:
            if r['status'] == 'kept': f.write('\t'.join(str(r.get(k, '')) for k in ['generic_name', 'appl', 'suppl', 'change_date', 'phrase1', 'phrase2', 'phrase_src']) + '\n')
    import collections
    print('walked', len(log), 'kept', sum(r['status'] == 'kept' for r in log), collections.Counter(r.get('reason') for r in log if r['status'] != 'kept'))
