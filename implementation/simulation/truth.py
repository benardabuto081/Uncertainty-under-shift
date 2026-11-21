"""Conditional truth for the fitted ensembles (simulation specification section 6).

For each outer fold the fitted ensemble is evaluated on large fresh samples: fresh participants at that fold's TRAINING sites (held-in truth)
and fresh participants at NEW sites drawn from the same site distribution (held-out truth). The same estimand code as the sample analysis is used.
Fold-arm sizes are proportional to the sample's fold-arm sizes (multiplier m_truth), so pooling weights match.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from .datagen import draw_participants, draw_site_params
from .inference import estimands
from .metrics import auroc_counts
from .pipeline import Records
from .scores import ensemble_scores, error_indicator
from .learner import ensemble_predict


def compute_truth(sc, params, design, members_per_fold, rec, rng, m_truth=10, n_new_sites=60, c=0.8, omega=None, return_records=False):
    K = design.K
    mean_size = float(np.mean(params.sizes))
    sc_new = replace(sc, n_sites=n_new_sites, n_total=int(round(mean_size * n_new_sites)))
    cols = {k: [] for k in ("out_fold", "in_fold", "y", "out_u", "out_mi", "out_conf", "out_err", "in_u", "in_mi", "in_conf", "in_err")}
    conc = {"in": np.zeros(K), "out": np.zeros(K)}
    pairs = {"in": np.zeros(K), "out": np.zeros(K)}
    nan = np.nan
    for k in range(K):
        n_out = m_truth * design.folds[k]["held_out"].size
        n_in = m_truth * design.folds[k]["held_in"].size
        members = members_per_fold[k]
        if n_out > 0:
            new_params = draw_site_params(rng, sc_new)
            sidx = rng.choice(n_new_sites, size=n_out, p=new_params.sizes / new_params.sizes.sum())
            xo, yo = draw_participants(rng, sc_new, new_params, sidx)
            s = ensemble_scores(ensemble_predict(members, xo))
            c_, p_ = auroc_counts(s["p_bar"], yo)
            conc["out"][k] += c_
            pairs["out"][k] += p_
            cols["out_fold"].append(np.full(n_out, k)); cols["in_fold"].append(np.full(n_out, -1)); cols["y"].append(yo)
            cols["out_u"].append(s["u_H"]); cols["out_mi"].append(s["u_MI"]); cols["out_conf"].append(s["conf"])
            cols["out_err"].append(error_indicator(s["p_bar"], yo))
            for key in ("in_u", "in_mi", "in_conf"):
                cols[key].append(np.full(n_out, nan))
            cols["in_err"].append(np.zeros(n_out, dtype=int))
        if n_in > 0:
            train_sites = np.flatnonzero(design.site_group != k)
            w = params.sizes[train_sites] / params.sizes[train_sites].sum()
            sidx = rng.choice(train_sites, size=n_in, p=w)
            xi, yi = draw_participants(rng, sc, params, sidx)
            s = ensemble_scores(ensemble_predict(members, xi))
            c_, p_ = auroc_counts(s["p_bar"], yi)
            conc["in"][k] += c_
            pairs["in"][k] += p_
            cols["out_fold"].append(np.full(n_in, -1)); cols["in_fold"].append(np.full(n_in, k)); cols["y"].append(yi)
            for key in ("out_u", "out_mi", "out_conf"):
                cols[key].append(np.full(n_in, nan))
            cols["out_err"].append(np.zeros(n_in, dtype=int))
            cols["in_u"].append(s["u_H"]); cols["in_mi"].append(s["u_MI"]); cols["in_conf"].append(s["conf"])
            cols["in_err"].append(error_indicator(s["p_bar"], yi))
    cat = {k: np.concatenate(v) for k, v in cols.items()}
    n = cat["y"].size
    truth_rec = Records(K=K, site=np.zeros(n, dtype=int), tau_c=rec.tau_c, tau_d=rec.tau_d, **cat)
    est = estimands(truth_rec, c=c, tie_seed=0)
    out = dict(est)
    for arm in ("in", "out"):
        ok = pairs[arm] > 0
        out["class_auroc_" + arm] = float(conc[arm].sum() / pairs[arm].sum()) if ok.any() else np.nan
    # gate target: weighted mean over folds of the true held-out classification AUROC of the fitted outer ensembles
    ok = pairs["out"] > 0
    fold_auc = np.full(K, np.nan)
    fold_auc[ok] = conc["out"][ok] / pairs["out"][ok]
    w = (np.ones(K) if omega is None else np.asarray(omega))[ok]
    out["gamma_true_outer"] = float((w / w.sum() * fold_auc[ok]).sum()) if ok.any() else np.nan
    return (out, truth_rec) if return_records else out
