"""Uncertainty scores for a binary-classification ensemble (Part 1 section 2).

P has shape (M, n): P[m, i] is member m's probability of the positive class (PD) for participant i.
All entropies are in nats. Higher score = more uncertain.
"""
from __future__ import annotations

import numpy as np
from scipy.special import xlogy


def binary_entropy(p):
    p = np.asarray(p, dtype=float)
    return -(xlogy(p, p) + xlogy(1.0 - p, 1.0 - p))


def ensemble_scores(P):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    p_bar = P.mean(axis=0)
    u_H = binary_entropy(p_bar)                         # predictive entropy of the ensemble mean (primary)
    u_A = binary_entropy(P).mean(axis=0)                # expected member entropy
    u_MI = np.maximum(u_H - u_A, 0.0)                   # mutual information; clipped at 0 against rounding error
    conf = np.maximum(p_bar, 1.0 - p_bar)               # maximum confidence of the ensemble mean
    u_MMC = 1.0 - np.maximum(P, 1.0 - P).mean(axis=0)   # mean per-member confidence baseline
    return {"p_bar": p_bar, "u_H": u_H, "u_MI": u_MI, "u_A": u_A, "u_MMC": u_MMC, "conf": conf}


def predicted_class(p_bar, threshold=0.5):
    return (np.asarray(p_bar) >= threshold).astype(int)


def error_indicator(p_bar, y, threshold=0.5):
    return (predicted_class(p_bar, threshold) != np.asarray(y)).astype(int)
