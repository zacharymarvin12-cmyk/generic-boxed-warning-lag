import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stats
def test_wilson(): p,l,h = stats.wilson(50,100); assert abs(p-.5)<1e-9 and 0.40<l<0.41 and 0.59<h<0.60
def test_boot():
    x = np.random.default_rng(1).normal(1,1,400); e,l,h = stats.bootstrap_ci(np.mean, x); assert l<e<h and l>0.8 and h<1.2
def test_cluster_boot():
    x = np.arange(100.); c = np.repeat(np.arange(10),10); e,l,h = stats.bootstrap_ci(np.mean, x, clusters=c); assert l<e<h
def test_decide():
    assert stats.decide(0.3,0.5,0.2,0.0)=='GO'; assert stats.decide(-0.3,-0.1,0.2,0.0)=='KILL'; assert stats.decide(-0.1,0.4,0.2,0.0)=='PIVOT'
    assert stats.decide(0.01,0.05,0.1,0.2,higher_is_better=False)=='GO'
