"""All candidate interval procedures for D1, D2, D3 from one set of resamples (shares the expensive resampling work)."""
from __future__ import annotations

import numpy as np
from scipy.stats import t as t_dist

from .inference import (ESTIMAND_KEYS, estimands, p1_percentile, p2_bootstrap_se_t, site_resample, two_stage_resample)


def jackknife_interval(theta_hat, values, alpha=0.05):
    """Delete-one-site jackknife interval from the leave-one-site-out values (same formula as P3 in inference.py)."""
    v = np.asarray(values, dtype=float)
    S = v.size
    if S < 3 or not np.isfinite(theta_hat) or not np.isfinite(v).all():
        return {"lo": np.nan, "hi": np.nan, "p": np.nan, "n_used": int(np.isfinite(v).sum())}
    se = float(np.sqrt((S - 1) / S * np.sum((v - v.mean()) ** 2)))
    crit = float(t_dist.ppf(1 - alpha / 2, S - 1))
    p = float(2 * (1 - t_dist.cdf(abs(theta_hat) / se, S - 1))) if se > 0 else np.nan
    return {"lo": theta_hat - crit * se, "hi": theta_hat + crit * se, "p": p, "n_used": int(S)}


def all_procedures(rec, B, rng, c=0.8, alpha=0.05, tie_seed=0, extended=False):
    """Return (theta dict, {estimand: {"P1": .., "P2": .., "P3": ..}}). Each participant carries both predictions in every resample."""
    site = rec.site
    theta = estimands(rec, None, c, tie_seed)
    reps = np.full((B, len(ESTIMAND_KEYS)), np.nan)
    for b in range(B):
        e = estimands(rec, two_stage_resample(rng, site), c, tie_seed)
        reps[b] = [e[k] for k in ESTIMAND_KEYS]
    sites = np.unique(site)
    jk = np.full((sites.size, len(ESTIMAND_KEYS)), np.nan)
    for i, s in enumerate(sites):
        e = estimands(rec, np.flatnonzero(site != s), c, tie_seed)
        jk[i] = [e[k] for k in ESTIMAND_KEYS]
    reps_b = None
    if extended:  # P1b, P2b: resample whole sites only; drawn after P1/P2 so their results are unchanged
        reps_b = np.full((B, len(ESTIMAND_KEYS)), np.nan)
        for b in range(B):
            e = estimands(rec, site_resample(rng, site), c, tie_seed)
            reps_b[b] = [e[k] for k in ESTIMAND_KEYS]
    out = {}
    for j, k in enumerate(ESTIMAND_KEYS):
        out[k] = {"P1": p1_percentile(theta[k], reps[:, j], alpha),
                  "P2": p2_bootstrap_se_t(theta[k], reps[:, j], sites.size, alpha),
                  "P3": jackknife_interval(theta[k], jk[:, j], alpha)}
        if extended:
            out[k]["P1b"] = p1_percentile(theta[k], reps_b[:, j], alpha)
            out[k]["P2b"] = p2_bootstrap_se_t(theta[k], reps_b[:, j], sites.size, alpha)
    return theta, out
