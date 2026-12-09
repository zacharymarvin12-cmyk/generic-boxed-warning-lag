"""Unit tests for scripts/fetch_raw.py (offline: no network is touched)."""
import hashlib
import importlib.util
import io
import json
import ssl
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("fetch_raw", ROOT / "scripts" / "fetch_raw.py")
fr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fr)

H = lambda b: hashlib.sha256(b).hexdigest()

DM_SNAP = json.dumps({"data": {"history": [1]}, "metadata": {"db_published_date": fr.SNAPSHOT_DB_PUBLISHED_DATE}}).encode()
DM_LIVE = DM_SNAP.replace(fr.SNAPSHOT_DB_PUBLISHED_DATE.encode(), b"Dec 08, 2026 09:54:31PM EST")
FDA_SNAP = b'{"meta": {"last_updated": "2026-12-05"}, "results": [1, 2]}'
FDA_LIVE = FDA_SNAP.replace(b"2026-12-05", b"2026-12-09")


def test_exact_match():
    assert fr.classify(DM_SNAP, H(DM_SNAP)) == "OK"


def test_dailymed_stamp_only_drift():
    assert fr.classify(DM_LIVE, H(DM_SNAP)) == "STAMP"


def test_openfda_stamp_only_drift():
    assert fr.classify(FDA_LIVE, H(FDA_SNAP)) == "STAMP"


def test_content_drift_is_not_stamp_only():
    changed = FDA_LIVE.replace(b'[1, 2]', b'[1, 2, 3]')
    assert fr.classify(changed, H(FDA_SNAP)) == "CONTENT"
    changed_dm = DM_LIVE.replace(b'[1]', b'[1, 2]')
    assert fr.classify(changed_dm, H(DM_SNAP)) == "CONTENT"


def test_no_stamp_and_different_is_content():
    assert fr.classify(b"abc", H(b"abd")) == "CONTENT"


class _Resp(io.BytesIO):
    status = 200
    def __enter__(self): return self
    def __exit__(self, *a): return False


def test_get_retries_url_ssl_and_timeout_errors_then_succeeds():
    calls = []
    errs = [urllib.error.URLError(ssl.SSLError("handshake timed out")), TimeoutError("t"), ConnectionResetError("r")]

    def fake(req, timeout):
        calls.append(1)
        if errs:
            raise errs.pop(0)
        return _Resp(b"ok")

    slept = []
    status, body = fr.get("http://x", _urlopen=fake, _sleep=slept.append)
    assert (status, body) == (200, b"ok") and len(calls) == 4 and slept == [5, 15, 45]


def test_get_retries_503_and_gives_up_after_three_retries():
    def fake(req, timeout):
        raise urllib.error.HTTPError("http://x", 503, "unavail", {}, io.BytesIO(b"x"))
    slept = []
    status, body = fr.get("http://x", _urlopen=fake, _sleep=slept.append)  # last attempt returns the 503 itself
    assert status == 503 and slept == [5, 15, 45]


def test_get_does_not_retry_404():
    n = []
    def fake(req, timeout):
        n.append(1)
        raise urllib.error.HTTPError("http://x", 404, "nf", {}, io.BytesIO(b"gone"))
    assert fr.get("http://x", _urlopen=fake, _sleep=lambda s: None) == (404, b"gone") and len(n) == 1


def test_get_raises_after_persistent_network_error():
    def fake(req, timeout):
        raise urllib.error.URLError("down")
    try:
        fr.get("http://x", _urlopen=fake, _sleep=lambda s: None)
        assert False
    except urllib.error.URLError:
        pass


def _setup_main(tmp_path, monkeypatch, bodies, served):
    raw = tmp_path / "raw"; raw.mkdir()
    probes = raw / "PROBES.tsv"
    rows = [f"{n[:-5]}\t2026-12-07 09:00:00 EST\tGET\t200\t1\thttp://example/{n}" for n in bodies]
    probes.write_text("\n".join(rows) + "\n")
    sums = raw / "SHA256SUMS"
    sums.write_text(f"{H(probes.read_bytes())}  raw/PROBES.tsv\n" + "".join(f"{H(b)}  raw/{n}\n" for n, b in bodies.items()))
    monkeypatch.setattr(fr, "RAW", raw); monkeypatch.setattr(fr, "SUMS", sums); monkeypatch.setattr(fr, "PROBES", probes)
    monkeypatch.setattr(fr.time, "sleep", lambda s: None)
    def fake_get(url, data=None, timeout=60):
        v = served[url.rsplit("/", 1)[1]]
        if isinstance(v, Exception):
            raise v
        return 200, v
    monkeypatch.setattr(fr, "get", fake_get)


def test_main_reports_stamp_content_error_separately(tmp_path, monkeypatch, capsys):
    bodies = {"dm_hist_a.body": DM_SNAP, "ofda_x.body": FDA_SNAP, "ofda_y.body": b'{"meta": {"last_updated": "2026-12-05"}, "r": 1}',
              "ofda_z.body": b"same", "ofda_w.body": b"w"}
    served = {"dm_hist_a.body": DM_LIVE, "ofda_x.body": FDA_LIVE, "ofda_y.body": b'{"meta": {"last_updated": "2026-12-09"}, "r": 2}',
              "ofda_z.body": b"same", "ofda_w.body": urllib.error.URLError("down")}
    _setup_main(tmp_path, monkeypatch, bodies, served)
    rc = fr.main()
    out = capsys.readouterr()
    assert rc == 1
    assert "MISMATCH-STAMP dm_hist_a.body" in out.out and "MISMATCH-STAMP ofda_x.body" in out.out
    assert "MISMATCH-CONTENT ofda_y.body" in out.out
    assert "ERROR ofda_w" in out.err
    assert "verified=2 stamp_only_drift=2 content_drift=1 skipped=0 missing=0 errors=1" in out.out  # PROBES.tsv + ofda_z


def test_main_exit_3_when_only_stamp_drift(tmp_path, monkeypatch, capsys):
    _setup_main(tmp_path, monkeypatch, {"dm_hist_a.body": DM_SNAP}, {"dm_hist_a.body": DM_LIVE})
    assert fr.main() == 3


def test_main_exit_0_when_all_match(tmp_path, monkeypatch, capsys):
    _setup_main(tmp_path, monkeypatch, {"ofda_z.body": b"same"}, {"ofda_z.body": b"same"})
    assert fr.main() == 0
