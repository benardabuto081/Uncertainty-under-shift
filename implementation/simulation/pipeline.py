"""Outer evaluation pipeline (Part 1 section 4, steps 3 to 5): train one ensemble per outer fold, predict, score.

Produces participant-level Records: one held-out prediction per participant and, where an eligible held-in fold exists, one held-in prediction.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .learner import LearnerConfig, ensemble_predict, train_ensemble
from .metrics import region_thresholds
from .scores import ensemble_scores, error_indicator


@dataclass
class Records:
    K: int
    site: np.ndarray
    y: np.ndarray
    out_fold: np.ndarray
    out_u: np.ndarray
    out_mi: np.ndarray
    out_conf: np.ndarray
    out_err: np.ndarray
    in_fold: np.ndarray      # -1 where no eligible held-in fold exists
    in_u: np.ndarray
    in_mi: np.ndarray
    in_conf: np.ndarray
    in_err: np.ndarray
    tau_c: np.ndarray        # per-fold thresholds from validation data only
    tau_d: np.ndarray


def member_seeds(master_seed: int, fold: int, M: int):
    ss = np.random.SeedSequence([int(master_seed), int(fold)])
    return [int(s.generate_state(1)[0]) for s in ss.spawn(M)]


def run_outer(x, y, site, design, M, master_seed, cfg: LearnerConfig = LearnerConfig(),
              conf_top_fraction=0.5, mi_low_fraction=0.5, return_members=False):
    n = y.size
    K = design.K
    rec = Records(
        K=K, site=site.copy(), y=y.copy(),
        out_fold=design.site_group[site].astype(int),
        out_u=np.full(n, np.nan), out_mi=np.full(n, np.nan), out_conf=np.full(n, np.nan), out_err=np.zeros(n, dtype=int),
        in_fold=design.a.astype(int).copy(),
        in_u=np.full(n, np.nan), in_mi=np.full(n, np.nan), in_conf=np.full(n, np.nan), in_err=np.zeros(n, dtype=int),
        tau_c=np.zeros(K), tau_d=np.zeros(K))
    all_members = []
    for k, f in enumerate(design.folds):
        members = train_ensemble(x[f["train"]], y[f["train"]], x[f["val"]], y[f["val"]], member_seeds(master_seed, k, M), cfg)
        all_members.append(members)
        sv = ensemble_scores(ensemble_predict(members, x[f["val"]]))
        rec.tau_c[k], rec.tau_d[k] = region_thresholds(sv["conf"], sv["u_MI"], conf_top_fraction, mi_low_fraction)
        for arm, idx in (("out", f["held_out"]), ("in", f["held_in"])):
            if idx.size == 0:
                continue
            s = ensemble_scores(ensemble_predict(members, x[idx]))
            getattr(rec, arm + "_u")[idx] = s["u_H"]
            getattr(rec, arm + "_mi")[idx] = s["u_MI"]
            getattr(rec, arm + "_conf")[idx] = s["conf"]
            getattr(rec, arm + "_err")[idx] = error_indicator(s["p_bar"], y[idx])
    return (rec, all_members) if return_members else rec
