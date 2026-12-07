import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from decide import decide

def test_frame_fail():
    assert decide(200, 50, [1]*200, 0.0, False)[0] == "INCONCLUSIVE (frame)"
def test_a4_over_third():
    assert decide(200, 50, [1]*200, 0.0, True, neg_unavail=11, walked=30)[0] == "INCONCLUSIVE (frame)"
def test_a4_exactly_third_ok():
    assert decide(200, 50, [1]*200, 0.0, True, neg_unavail=10, walked=30)[0] == "GO"
def test_a4_precedes_infeasible():
    assert decide(10, 0, [1]*10, 0.0, True, neg_unavail=20, walked=30)[0] == "INCONCLUSIVE (frame)"
def test_infeasible():
    assert decide(59, 59, [1]*59, 0.0, True)[0] == "KILL (infeasible)"
def test_boundary_60_go():
    c, d = decide(60, 30, [1]*60, None, True)
    assert c == "GO" and d["rho"] == 0.20
def test_rare_zero():
    assert decide(100, 0, [1]*100, 0.0, True)[0] == "KILL (rare)"
def test_rho_floor_and_icc():
    c, d = decide(100, 10, [10]*10, 0.05, True); assert d["rho"] == 0.20
    c2, d2 = decide(100, 10, [10]*10, 0.6, True); assert d2["rho"] == 0.6 and d2["n_eff"] < d["n_eff"]
def test_clustering_can_flip():
    # 8/100 iid LB ~4.1% -> already rare; 15/100: iid GO, heavy clustering -> rare
    assert decide(100, 15, [1]*100, 0.0, True)[0] == "GO"
    assert decide(100, 15, [50, 50], 0.9, True)[0] == "KILL (rare)"
def test_sizes_mismatch():
    with pytest.raises(ValueError): decide(100, 10, [1]*99, 0.0, True)
