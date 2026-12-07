"""Polite read-only fetcher: UA lab-scout/0.1 (research), >=2 s between requests, raw saved.
Raises Stop on 4xx/5xx or challenge text (SrLC rule: never retry around it)."""
import os, time, json, hashlib, urllib.request, urllib.parse, urllib.error, datetime, zoneinfo
UA = 'lab-scout/0.1 (research)'
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw')
_last = [0.0]
class Stop(Exception): pass
def _now(): return datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M:%S %Z')
def get(rid, url, data=None, cache=True, allow404=False):
    os.makedirs(RAW, exist_ok=True)
    p = os.path.join(RAW, rid + '.body')
    if cache and os.path.exists(p):
        return open(p, 'rb').read()
    wait = 2.05 - (time.time() - _last[0])
    if wait > 0: time.sleep(wait)
    body = urllib.parse.urlencode(data, doseq=True).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers={'User-Agent': UA})
    ts = _now(); code = None
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            b = r.read(); code = r.status; ct = r.headers.get('Content-Type', '')
    except urllib.error.HTTPError as e:
        b = e.read(); code = e.code; ct = e.headers.get('Content-Type', '')
    _last[0] = time.time()
    with open(os.path.join(RAW, 'PROBES.tsv'), 'a') as f:
        f.write(f"{rid}\t{ts}\t{'POST' if body else 'GET'}\t{code}\t{len(b)}\t{url}\t{json.dumps(data) if data else ''}\n")
    if code == 404 and allow404:
        open(p + '.404', 'wb').write(b); return None
    low = b[:20000].lower()
    if code >= 400 or b'captcha' in low or b'just a moment' in low or b'cf-chl' in low:
        open(p + '.err', 'wb').write(b)
        raise Stop(f"{rid} HTTP {code} {url}")
    open(p, 'wb').write(b)
    return b
