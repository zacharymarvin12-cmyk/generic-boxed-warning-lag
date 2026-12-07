import sys, math, json, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icc
# Montelukast peek (scouting/raw/board6_domains_20261206/d1_mont_list_all.body, 2026-12-06 19:17:07 EST):
# (SPLs, exposed) per labeler, 36 labelers, 68 SPLs, 13 exposed.
MONT = [(11,10),(6,0),(4,3),(4,0),(3,0)] + [(2,0)]*9 + [(1,0)]*22
def groups(spec): return [[1]*e + [0]*(n-e) for n, e in spec]
def test_mont_icc():
    r = icc.anova_icc(groups(MONT)); assert abs(r - 0.6789) < 0.001, r
def test_mont_neff_and_lb():
    sizes = [n for n, _ in MONT]
    assert abs(icc.kish_neff(sizes, 0.20) - 43.79) < 0.01
    r = icc.anova_icc(groups(MONT)); ne = icc.kish_neff(sizes, r); assert abs(ne - 23.64) < 0.01
    assert abs(icc.wilson_lb_at_neff(13, 68, 68) - 0.1153) < 0.0005      # SPL unit, iid
    assert abs(icc.wilson_lb_at_neff(2, 36, 36) - 0.0154) < 0.0005       # labeler unit
    assert abs(icc.wilson_lb_at_neff(13, 68, ne) - 0.0811) < 0.0005
def test_mont_from_raw_file():
    f = '/workspace/lab/scouting/raw/board6_domains_20261206/d1_mont_list_all.body'
    if not os.path.exists(f): return
    g = collections.defaultdict(list)
    for r in json.load(open(f))['results']:
        m = r['openfda'].get('manufacturer_name', ['?'])[0]
        g[m].append(0 if 'SERIOUS NEUROPSYCHIATRIC EVENTS' in json.dumps(r).upper() else 1)
    assert sorted((len(v), sum(v)) for v in g.values()) == sorted(MONT)
def test_extremes_and_guards():
    assert abs(icc.anova_icc([[1,1],[0,0],[1,1],[0,0]]) - 1.0) < 1e-9
    assert icc.anova_icc([[1,0],[1,0],[0,1]]) < 0
    assert icc.kish_neff([1]*50, 0.9) == 50
    for bad in ([[1]], [[True, 0], [1, 0]], [[1, float('nan')], [0, 1]]):
        try: icc.anova_icc(bad); assert False
        except ValueError: pass
    for rho in (-0.1, 1.5, float('nan'), True):
        try: icc.kish_neff([2, 2], rho); assert False
        except ValueError: pass
