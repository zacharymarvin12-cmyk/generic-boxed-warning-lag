"""HS-D1 decision rule. PREREG_B6_D1 (1ce90091) section 5 + AMENDMENTS A4 (f1c4fa7c).
Pure function, no I/O. Research screen only; not clinical guidance."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_lib'))
from icc import kish_neff, wilson_lb_at_neff  # /workspace/lab/_lib/icc.py (brief said scouting/_lib; that path does not exist)

def decide(n_pairs, k, labeler_sizes, icc_hat, frame_ok, neg_unavail=0, walked=0):
    """Returns (call, details). frame_ok False = RMC fallback with <30 events.
    A4: neg_unavail/walked > 1/3 -> INCONCLUSIVE (frame)."""
    d = {"n_pairs": n_pairs, "k": k, "icc_hat": icc_hat, "neg_unavail": neg_unavail, "walked": walked}
    if not frame_ok:
        return "INCONCLUSIVE (frame)", dict(d, rule="frame_ok False (RMC fallback <30 events)")
    if walked > 0 and 3 * neg_unavail > walked:
        return "INCONCLUSIVE (frame)", dict(d, rule="A4: >1/3 walked events replaced neg-control unavailable")
    if n_pairs < 60:
        return "KILL (infeasible)", dict(d, rule="n_pairs < 60")
    if sum(labeler_sizes) != n_pairs:
        raise ValueError("labeler_sizes must sum to n_pairs")
    rho = max(0.20, icc_hat if icc_hat is not None else 0.20)
    neff = kish_neff(list(labeler_sizes), rho)
    lb = wilson_lb_at_neff(k, n_pairs, neff)
    d.update(rho=rho, n_eff=neff, p=k / n_pairs, wilson_lb=lb)
    if lb < 0.05:
        return "KILL (rare)", dict(d, rule="Wilson LB at n_eff < 5%")
    return "GO", dict(d, rule="Wilson LB at n_eff >= 5%")
