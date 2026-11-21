"""Estimands D1 to D3 from Records (Part 1 sections 5 and 7) and candidate interval procedures (Part 1 section 9).

Inference is conditional on the fitted ensembles: participants are resampled, models are not retrained.
Each participant carries BOTH predictions (held-in and held-out) through every resample, which preserves the pairing.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import t as t_dist

from .metrics import pooled_auroc, pooled_region, pooled_selective, region_counts

ESTIMAND_KEYS = ("D1", "D2", "D3")


def estimands(rec, idx=None, c=0.8, tie_seed=0, paired_only=False):
    """Compute D1, D2, D3 (primary score u_H) on the participants in idx (with multiplicity)."""
    idx = np.arange(rec.y.size) if idx is None else np.asarray(idx)
    if paired_only:
        idx = idx[rec.in_fold[idx] >= 0]
    rng = np.random.default_rng(tie_seed)
    arms = {"out": [], "in": []}
    regions = {"out": [], "in": []}
    for k in range(rec.K):
        for arm, fold_arr in (("out", rec.out_fold), ("in", rec.in_fold)):
            sel = idx[fold_arr[idx] == k]
            if sel.size == 0:
                continue
            u = getattr(rec, arm + "_u")[sel]
            e = getattr(rec, arm + "_err")[sel]
            arms[arm].append((u, e))
            regions[arm].append(region_counts(getattr(rec, arm + "_conf")[sel], getattr(rec, arm + "_mi")[sel],
                                              e, rec.tau_c[k], rec.tau_d[k]))
    auc = {a: pooled_auroc(arms[a]) for a in arms}
    sel_out = pooled_selective(arms["out"], c, rng)
    sel_in = pooled_selective(arms["in"], c, rng)
    reg_out = pooled_region(regions["out"])
    reg_in = pooled_region(regions["in"])
    return {"D1": auc["in"] - auc["out"], "D2": sel_in["G"] - sel_out["G"], "D3": reg_out["pi"] - reg_in["pi"],
            "auroc_in": auc["in"], "auroc_out": auc["out"], "G_in": sel_in["G"], "G_out": sel_out["G"],
            "R_all_in": sel_in["R_all"], "R_all_out": sel_out["R_all"], "pi_in": reg_in["pi"], "pi_out": reg_out["pi"]}


def two_stage_resample(rng, site):
    """Resample sites with replacement, then participants within each drawn site (with replacement)."""
    sites = np.unique(site)
    members = {s: np.flatnonzero(site == s) for s in sites}
    drawn = rng.choice(sites, size=sites.size, replace=True)
    parts = []
    for s in drawn:
        m = members[s]
        parts.append(rng.choice(m, size=m.size, replace=True))
    return np.concatenate(parts)


def site_resample(rng, site):
    """Resample whole sites with replacement and keep every participant of each drawn site (no within-site resampling)."""
    sites = np.unique(site)
    members = {s: np.flatnonzero(site == s) for s in sites}
    drawn = rng.choice(sites, size=sites.size, replace=True)
    return np.concatenate([members[s] for s in drawn])


def _finite(a):
    a = np.asarray(a, dtype=float)
    return a[np.isfinite(a)]


def bootstrap_replicates(stat_fn, site, B, rng, resampler=None):
    """stat_fn(idx) -> float. Returns B replicates of the statistic; default resampler is the two-stage site-then-participant scheme."""
    draw = two_stage_resample if resampler is None else resampler
    return np.array([stat_fn(draw(rng, site)) for _ in range(B)], dtype=float)


def p1_percentile(theta_hat, reps, alpha=0.05):
    """P1: percentile interval; p-value by inversion (2 * min tail proportion, with +1 correction)."""
    r = _finite(reps)
    if r.size < 20 or not np.isfinite(theta_hat):
        return {"lo": np.nan, "hi": np.nan, "p": np.nan, "n_used": int(r.size)}
    lo, hi = np.quantile(r, [alpha / 2, 1 - alpha / 2])
    below = (np.sum(r <= 0) + 1) / (r.size + 1)
    above = (np.sum(r >= 0) + 1) / (r.size + 1)
    return {"lo": float(lo), "hi": float(hi), "p": float(min(1.0, 2 * min(below, above))), "n_used": int(r.size)}


def p2_bootstrap_se_t(theta_hat, reps, n_sites, alpha=0.05):
    """P2: bootstrap standard error with a t critical value on S - 1 degrees of freedom."""
    r = _finite(reps)
    if r.size < 20 or not np.isfinite(theta_hat) or n_sites < 2:
        return {"lo": np.nan, "hi": np.nan, "p": np.nan, "n_used": int(r.size)}
    se = float(np.std(r, ddof=1))
    crit = float(t_dist.ppf(1 - alpha / 2, n_sites - 1))
    p = float(2 * (1 - t_dist.cdf(abs(theta_hat) / se, n_sites - 1))) if se > 0 else np.nan
    return {"lo": theta_hat - crit * se, "hi": theta_hat + crit * se, "p": p, "n_used": int(r.size)}


def p3_jackknife_sites(stat_fn, theta_hat, site, alpha=0.05):
    """P3: delete-one-site jackknife with a t interval on S - 1 degrees of freedom."""
    sites = np.unique(site)
    S = sites.size
    if S < 3 or not np.isfinite(theta_hat):
        return {"lo": np.nan, "hi": np.nan, "p": np.nan, "n_used": 0}
    reps = np.array([stat_fn(np.flatnonzero(site != s)) for s in sites], dtype=float)
    r = _finite(reps)
    if r.size < S:
        return {"lo": np.nan, "hi": np.nan, "p": np.nan, "n_used": int(r.size)}
    se = float(np.sqrt((S - 1) / S * np.sum((r - r.mean()) ** 2)))
    crit = float(t_dist.ppf(1 - alpha / 2, S - 1))
    p = float(2 * (1 - t_dist.cdf(abs(theta_hat) / se, S - 1))) if se > 0 else np.nan
    return {"lo": theta_hat - crit * se, "hi": theta_hat + crit * se, "p": p, "n_used": int(r.size)}


def holm_adjust(pvals):
    """Holm step-down adjusted p-values (NaN stays NaN and counts as 1 for ordering)."""
    p = np.asarray(pvals, dtype=float)
    m = p.size
    filled = np.where(np.isfinite(p), p, 1.0)
    order = np.argsort(filled)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * filled[i]))
        adj[i] = running
    return np.where(np.isfinite(p), adj, np.nan)


def holm_reject(pvals, alpha=0.05):
    return holm_adjust(pvals) <= alpha
