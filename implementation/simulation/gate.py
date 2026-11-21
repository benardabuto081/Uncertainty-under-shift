"""Feasibility gate G1 (Part 1 section 10).

Inside each outer fold the development pool is split by SITE into K_in inner groups; M_g models per inner fold are trained on the other inner groups
and predict the held-out inner group. No outer test participant or label is used. One global statistic is formed (fixed weights proportional to
development-pool size) and a one-sided lower bound is computed with the candidate procedures. The decision (pass iff lower bound > 0.5 + delta) is applied
by the caller, so delta can be scanned. The gate is global: all outer folds proceed or none.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.stats import t as t_dist

from .design import group_sites
from .inference import bootstrap_replicates, site_resample
from .learner import LearnerConfig, ensemble_predict, train_ensemble
from .metrics import auroc_counts


@dataclass
class GateRecords:
    K: int
    gk: np.ndarray        # outer fold of each inner prediction
    gj: np.ndarray        # inner fold
    gi: np.ndarray        # participant index
    gsite: np.ndarray
    gy: np.ndarray
    gp: np.ndarray        # mean probability of the M_g inner models
    omega: np.ndarray     # fixed weights per outer fold, proportional to development-pool size
    n_participants: int


def _split_train_val(rng, idx, site, y, f_val):
    strata = site[idx] * 2 + y[idx]
    val_parts = []
    for key in np.unique(strata):
        part = idx[strata == key]
        n_val = int(round(f_val * part.size))
        if n_val > 0:
            val_parts.append(rng.choice(part, size=n_val, replace=False))
    val = np.sort(np.concatenate(val_parts)) if val_parts else np.array([], dtype=int)
    return np.setdiff1d(idx, val), val


def build_gate_records(x, y, site, design, K_in, M_g, master_seed, cfg: LearnerConfig = LearnerConfig(), f_val=0.2):
    n = y.size
    rows = {k: [] for k in ("gk", "gj", "gi", "gsite", "gy", "gp")}
    dev_sizes = np.zeros(design.K)
    for k, f in enumerate(design.folds):
        dev = np.concatenate([f["train"], f["val"]])
        dev_sites = np.unique(site[dev])
        if dev_sites.size < K_in:
            raise ValueError("fewer development sites than inner groups")
        dev_sizes[k] = dev.size
        sizes = np.array([(site[dev] == s).sum() for s in dev_sites])
        pd_counts = np.array([y[dev][site[dev] == s].sum() for s in dev_sites])
        rng = np.random.default_rng(np.random.SeedSequence([int(master_seed), 7000 + k]))
        grp_of_site = dict(zip(dev_sites, group_sites(rng, sizes, pd_counts, K_in)))
        grp = np.array([grp_of_site[s] for s in site[dev]])
        for j in range(K_in):
            test = dev[grp == j]
            rest = dev[grp != j]
            tr, va = _split_train_val(rng, rest, site, y, f_val)
            ss = np.random.SeedSequence([int(master_seed), 1000 + k, j])
            seeds = [int(c.generate_state(1)[0]) for c in ss.spawn(M_g)]
            members = train_ensemble(x[tr], y[tr], x[va], y[va], seeds, cfg)
            p = ensemble_predict(members, x[test]).mean(axis=0)
            rows["gk"].append(np.full(test.size, k))
            rows["gj"].append(np.full(test.size, j))
            rows["gi"].append(test)
            rows["gsite"].append(site[test])
            rows["gy"].append(y[test])
            rows["gp"].append(p)
    cat = {k: np.concatenate(v) for k, v in rows.items()}
    return GateRecords(K=design.K, omega=dev_sizes / dev_sizes.sum(), n_participants=n, **cat)


def gate_statistic(gr, rows=None):
    """Global statistic: weighted mean over outer folds of the pair-weighted inner held-out-site classification AUROC."""
    sel = np.arange(gr.gk.size) if rows is None else np.asarray(rows)
    conc = np.zeros(gr.K)
    pairs = np.zeros(gr.K)
    key = gr.gk[sel] * 10000 + gr.gj[sel]
    for kv in np.unique(key):
        m = sel[key == kv]
        c, p = auroc_counts(gr.gp[m], gr.gy[m])
        k = int(kv // 10000)
        conc[k] += c
        pairs[k] += p
    ok = pairs > 0
    if not ok.any():
        return float("nan"), np.full(gr.K, np.nan)
    fold_auc = np.full(gr.K, np.nan)
    fold_auc[ok] = conc[ok] / pairs[ok]
    w = gr.omega[ok] / gr.omega[ok].sum()
    return float((w * fold_auc[ok]).sum()), fold_auc


def make_gate_stat(gr):
    """Statistic as a function of participant indices (with multiplicity), so site resampling carries all of a participant's inner predictions."""
    def stat(idx):
        counts = np.bincount(np.asarray(idx), minlength=gr.n_participants)
        rows = np.repeat(np.arange(gr.gi.size), counts[gr.gi])
        return gate_statistic(gr, rows)[0]
    return stat


def gate_bounds(gr, site, B, rng, alpha=0.05, extended=False):
    """One-sided lower (1 - alpha) bounds by P1 (percentile), P2 (bootstrap SE, t), P3 (delete-one-site jackknife, t)."""
    stat = make_gate_stat(gr)
    theta, fold_auc = gate_statistic(gr)
    out = {"theta": theta, "fold_auc": fold_auc, "S_eval": int(np.unique(gr.gsite).size)}
    if not np.isfinite(theta) or out["S_eval"] < 3:
        out.update({"L_P1": np.nan, "L_P2": np.nan, "L_P3": np.nan})
        if extended:
            out.update({"L_P1b": np.nan, "L_P2b": np.nan})
        return out
    reps = bootstrap_replicates(stat, site, B, rng)
    r = reps[np.isfinite(reps)]
    crit = float(t_dist.ppf(1 - alpha, out["S_eval"] - 1))
    out["L_P1"] = float(np.quantile(r, alpha)) if r.size >= 20 else np.nan
    out["L_P2"] = float(theta - crit * np.std(r, ddof=1)) if r.size >= 20 else np.nan
    sites = np.unique(gr.gsite)
    jk = np.array([stat(np.flatnonzero(site != s)) for s in sites], dtype=float)
    jk = jk[np.isfinite(jk)]
    S = sites.size
    if jk.size == S:
        se = float(np.sqrt((S - 1) / S * np.sum((jk - jk.mean()) ** 2)))
        out["L_P3"] = float(theta - crit * se)
    else:
        out["L_P3"] = np.nan
    if extended:  # whole-site resampling variants, drawn after the standard ones
        rb = bootstrap_replicates(stat, site, B, rng, resampler=site_resample)
        rb = rb[np.isfinite(rb)]
        out["L_P1b"] = float(np.quantile(rb, alpha)) if rb.size >= 20 else np.nan
        out["L_P2b"] = float(theta - crit * np.std(rb, ddof=1)) if rb.size >= 20 else np.nan
    return out
