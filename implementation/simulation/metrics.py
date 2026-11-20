"""Fold-arm metrics and pooling rules (Part 1 section 5).

A fold-arm is one ensemble evaluated on one arm (held-in or held-out) of one outer fold.
Rank and threshold WITHIN a fold-arm, then pool counts across folds. Scores from different ensembles are never ranked together.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import rankdata


def auroc_counts(score, positive):
    """Concordant pairs (ties count one half) and total pairs, errors as the positive class."""
    score = np.asarray(score, dtype=float)
    positive = np.asarray(positive).astype(bool)
    n_pos = int(positive.sum())
    n_neg = int((~positive).sum())
    pairs = n_pos * n_neg
    if pairs == 0:
        return 0.0, 0
    ranks = rankdata(score)  # average ranks handle ties
    u = ranks[positive].sum() - n_pos * (n_pos + 1) / 2.0
    return float(u), pairs


def pooled_auroc(fold_arms):
    """Pair-weighted average of fold-level AUROCs. fold_arms: iterable of (score, error). NaN if no pairs."""
    conc = 0.0
    pairs = 0
    for score, err in fold_arms:
        c, p = auroc_counts(score, err)
        conc += c
        pairs += p
    return conc / pairs if pairs > 0 else float("nan")


def accepted_mask(score, c, rng):
    """Accept the floor(c * n) lowest-score participants; ties broken by a seeded random order."""
    score = np.asarray(score, dtype=float)
    n = score.size
    m = int(np.floor(c * n + 1e-9))
    order = np.lexsort((rng.random(n), score))  # primary key score, secondary random
    mask = np.zeros(n, dtype=bool)
    mask[order[:m]] = True
    return mask


def selective_counts(score, err, c, rng):
    """Per fold-arm counts: n, errors E, accepted m, accepted errors, oracle accepted errors."""
    err = np.asarray(err).astype(int)
    n = err.size
    E = int(err.sum())
    mask = accepted_mask(score, c, rng)
    m = int(mask.sum())
    acc_err = int(err[mask].sum())
    oracle_err = max(0, E - (n - m))  # an oracle rejects the n - m cases, errors first
    return {"n": n, "E": E, "m": m, "acc_err": acc_err, "oracle_err": oracle_err}


def pooled_selective(fold_arms, c, rng):
    """Pooled R_all, R(c), R_oracle(c) and capture G(c) = (R_all - R) / (R_all - R_oracle). NaN when undefined."""
    tot = {"n": 0, "E": 0, "m": 0, "acc_err": 0, "oracle_err": 0}
    for score, err in fold_arms:
        s = selective_counts(score, err, c, rng)
        for key in tot:
            tot[key] += s[key]
    if tot["n"] == 0 or tot["m"] == 0:
        return {"R_all": float("nan"), "R": float("nan"), "R_oracle": float("nan"), "G": float("nan"), **tot}
    R_all = tot["E"] / tot["n"]
    R = tot["acc_err"] / tot["m"]
    R_orc = tot["oracle_err"] / tot["m"]
    denom = R_all - R_orc
    G = (R_all - R) / denom if denom > 1e-12 else float("nan")
    return {"R_all": R_all, "R": R, "R_oracle": R_orc, "G": G, **tot}


def region_thresholds(val_conf, val_mi, conf_top_fraction=0.5, mi_low_fraction=0.5):
    """H3 thresholds from VALIDATION data only: confident = confidence >= tau_c, low disagreement = MI <= tau_d."""
    tau_c = float(np.quantile(val_conf, 1.0 - conf_top_fraction))
    tau_d = float(np.quantile(val_mi, mi_low_fraction))
    return tau_c, tau_d


def region_counts(conf, mi, err, tau_c, tau_d):
    conf = np.asarray(conf)
    mi = np.asarray(mi)
    err = np.asarray(err).astype(int)
    in_c = (conf >= tau_c) & (mi <= tau_d)
    return {"n": int(err.size), "E": int(err.sum()), "n_in_C": int(in_c.sum()),
            "E_in_C": int(err[in_c].sum())}


def pooled_region(counts_list):
    tot = {"n": 0, "E": 0, "n_in_C": 0, "E_in_C": 0}
    for c in counts_list:
        for key in tot:
            tot[key] += c[key]
    pi = tot["E_in_C"] / tot["E"] if tot["E"] > 0 else float("nan")
    p_c = tot["n_in_C"] / tot["n"] if tot["n"] > 0 else float("nan")
    p_err_c = tot["E_in_C"] / tot["n_in_C"] if tot["n_in_C"] > 0 else float("nan")
    p_err = tot["E"] / tot["n"] if tot["n"] > 0 else float("nan")
    lift = p_err_c / p_err if (p_err > 0 and p_err_c == p_err_c) else float("nan")
    return {"pi": pi, "P_C": p_c, "P_err_given_C": p_err_c, "lift": lift, **tot}
