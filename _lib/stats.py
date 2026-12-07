"""Shared lab statistics helpers. Import with: sys.path.insert(0,'/workspace/lab/_lib'); import stats"""
import math, numpy as np

def wilson(k, n, z=1.959964):
    if n == 0: return (float('nan'),)*3
    p = k/n; d = 1+z*z/n
    c = (p+z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return p, c-h, c+h

def bootstrap_ci(stat, data, clusters=None, B=2000, alpha=0.05, seed=0):
    """Percentile bootstrap of stat(data_subset). data: numpy array or pandas DataFrame.
    clusters: optional array of cluster ids (resamples whole clusters)."""
    rng = np.random.default_rng(seed)
    n = len(data)
    take = (lambda idx: data.iloc[idx]) if hasattr(data, 'iloc') else (lambda idx: data[idx])
    if clusters is None:
        groups = None
    else:
        clusters = np.asarray(clusters); uniq = np.unique(clusters)
        groups = [np.flatnonzero(clusters == u) for u in uniq]
    est = stat(data); draws = []
    for _ in range(B):
        if groups is None: idx = rng.integers(0, n, n)
        else: idx = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        draws.append(stat(take(idx)))
    lo, hi = np.nanpercentile(draws, [100*alpha/2, 100*(1-alpha/2)])
    return est, lo, hi

def decide(ci_lo, ci_hi, go_threshold, kill_threshold, higher_is_better=True):
    """Generic pre-registered rule: GO if the whole CI clears go_threshold, KILL if the whole CI
    is on the wrong side of kill_threshold, otherwise PIVOT/INCONCLUSIVE. Projects may override,
    but must hash their rule in PREREG before outcomes are read."""
    if not higher_is_better:
        ci_lo, ci_hi, go_threshold, kill_threshold = -ci_hi, -ci_lo, -go_threshold, -kill_threshold
    if ci_lo >= go_threshold: return 'GO'
    if ci_hi < kill_threshold: return 'KILL'
    return 'PIVOT'
