"""One-way ANOVA ICC (ICC(1)) for a binary (or continuous) outcome nested in clusters,
Kish effective n, and Wilson lower bound at n_eff.  Added 2026-12-06 for PREREG_B6_D1 (CR-B6PACK F4).
Estimator (Donner 1986 / Shrout-Fleiss ICC(1) with unequal sizes):
  MSB = SSB/(k-1), MSW = SSW/(N-k), n0 = (N - sum(m_i^2)/N)/(k-1),
  ICC = (MSB - MSW) / (MSB + (n0-1)*MSW).  Negative estimates are returned as-is; callers clamp.
Kish n_eff = N / (1 + (m_w - 1)*rho), m_w = sum(m_i^2)/N (size-weighted mean cluster size).
"""
import math
from stats import wilson

def _check_groups(groups):
    if not isinstance(groups, (list, tuple)) or len(groups) < 2:
        raise ValueError("need >= 2 clusters")
    for g in groups:
        if not isinstance(g, (list, tuple)) or len(g) < 1:
            raise ValueError("each cluster needs >= 1 observation")
        for x in g:
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
                raise ValueError("observations must be finite numbers (use 0/1, not bool)")

def anova_icc(groups):
    """groups: list of lists of outcomes (one list per cluster). Returns ICC(1)."""
    _check_groups(groups)
    k = len(groups); N = sum(len(g) for g in groups)
    if N <= k:
        raise ValueError("need N > number of clusters (some cluster with >= 2 obs)")
    grand = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups)
    ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
    msb = ssb / (k - 1); msw = ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    den = msb + (n0 - 1) * msw
    if den == 0:
        return 0.0
    return (msb - msw) / den

def kish_neff(sizes, rho):
    if not sizes or any((not isinstance(s, int)) or isinstance(s, bool) or s < 1 for s in sizes):
        raise ValueError("sizes must be positive ints")
    if isinstance(rho, bool) or not isinstance(rho, (int, float)) or not math.isfinite(rho) or not 0 <= rho <= 1:
        raise ValueError("rho must be finite in [0,1]")
    N = sum(sizes); mw = sum(s * s for s in sizes) / N
    return N / (1 + (mw - 1) * rho)

def wilson_lb_at_neff(k_exposed, n, neff):
    """Wilson 95% lower bound with the observed share p=k/n applied at effective n."""
    if n <= 0 or neff <= 0:
        raise ValueError("n and neff must be > 0")
    p = k_exposed / n
    return wilson(p * neff, neff, z=1.959963985)[1]
