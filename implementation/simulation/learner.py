"""Small neural-network ensemble member in numpy for the simulation (one hidden layer, tanh, logistic output, Adam).

Members started from different seeds disagree, which a convex learner would not allow.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.special import expit


@dataclass(frozen=True)
class LearnerConfig:
    hidden: int = 16
    l2: float = 1e-3
    lr: float = 0.01
    batch_size: int = 64
    max_epochs: int = 150
    patience: int = 15


@dataclass
class Member:
    mean: np.ndarray
    std: np.ndarray
    W1: np.ndarray
    b1: np.ndarray
    W2: np.ndarray
    b2: float


def _forward(W1, b1, W2, b2, z):
    h = np.tanh(z @ W1 + b1)
    return h, expit(h @ W2 + b2)


def _bce(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def train_member(x, y, x_val, y_val, seed, cfg: LearnerConfig = LearnerConfig()) -> Member:
    """Train one member on (x, y). Early stopping on validation log-loss. Randomness only from `seed`."""
    rng = np.random.default_rng(seed)
    mean = x.mean(axis=0)
    std = x.std(axis=0)
    std = np.where(std < 1e-8, 1.0, std)
    z, zv = (x - mean) / std, (x_val - mean) / std
    n, d = z.shape
    W1 = rng.standard_normal((d, cfg.hidden)) / np.sqrt(d)
    b1 = np.zeros(cfg.hidden)
    W2 = rng.standard_normal(cfg.hidden) / np.sqrt(cfg.hidden)
    b2 = 0.0
    params = [W1, b1, W2, np.array([b2])]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    best = (np.inf, [p.copy() for p in params])
    bad, t = 0, 0
    for _ in range(cfg.max_epochs):
        order = rng.permutation(n)
        for start in range(0, n, cfg.batch_size):
            idx = order[start:start + cfg.batch_size]
            zb, yb = z[idx], y[idx]
            h, p = _forward(params[0], params[1], params[2], float(params[3][0]), zb)
            g_out = (p - yb) / zb.shape[0]
            grads = [None] * 4
            grads[2] = h.T @ g_out + cfg.l2 * params[2]
            grads[3] = np.array([g_out.sum()])
            g_h = np.outer(g_out, params[2]) * (1 - h ** 2)
            grads[0] = zb.T @ g_h + cfg.l2 * params[0]
            grads[1] = g_h.sum(axis=0)
            t += 1
            for k in range(4):
                m[k] = 0.9 * m[k] + 0.1 * grads[k]
                v[k] = 0.999 * v[k] + 0.001 * grads[k] ** 2
                mh, vh = m[k] / (1 - 0.9 ** t), v[k] / (1 - 0.999 ** t)
                params[k] = params[k] - cfg.lr * mh / (np.sqrt(vh) + 1e-8)
        _, pv = _forward(params[0], params[1], params[2], float(params[3][0]), zv)
        loss = _bce(pv, y_val)
        if loss < best[0] - 1e-6:
            best = (loss, [p.copy() for p in params])
            bad = 0
        else:
            bad += 1
            if bad >= cfg.patience:
                break
    W1, b1, W2, b2a = best[1]
    return Member(mean, std, W1, b1, W2, float(b2a[0]))


def predict_proba(member: Member, x):
    _, p = _forward(member.W1, member.b1, member.W2, member.b2, (x - member.mean) / member.std)
    return p


def train_ensemble(x, y, x_val, y_val, member_seeds, cfg: LearnerConfig = LearnerConfig()):
    """Members share the training split and differ only in seed (initialisation and minibatch order)."""
    return [train_member(x, y, x_val, y_val, s, cfg) for s in member_seeds]


def ensemble_predict(members, x):
    return np.vstack([predict_proba(mb, x) for mb in members])  # shape (M, n)
