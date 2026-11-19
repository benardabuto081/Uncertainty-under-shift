"""Evaluation design: site groups, single-assignment held-in folds, fold splits (Part 1 section 4).

Works on any (site, y) arrays, so the same code serves synthetic data now and metadata later.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Design:
    K: int
    site_group: np.ndarray   # group index per site
    a: np.ndarray            # held-in fold per participant; -1 if no eligible fold
    folds: list              # one dict per fold: train, val, held_in, held_out (index arrays)


def group_sites(rng, sizes, pd_counts, K):
    """Seeded greedy grouping balancing participant counts and PD counts across K groups."""
    n_sites = sizes.size
    if n_sites < K:
        raise ValueError("need at least K sites")
    size_target = max(sizes.sum() / K, 1.0)
    pd_target = max(pd_counts.sum() / K, 1.0)
    load = np.zeros(K)
    pd_load = np.zeros(K)
    group = np.empty(n_sites, dtype=int)
    order = np.lexsort((rng.random(n_sites), -sizes))  # largest first, random tie-break
    for s in order:
        cost = (load + sizes[s]) / size_target + (pd_load + pd_counts[s]) / pd_target
        candidates = np.flatnonzero(np.isclose(cost, cost.min()))
        g = int(rng.choice(candidates))
        group[s] = g
        load[g] += sizes[s]
        pd_load[g] += pd_counts[s]
    return group


def assign_heldin(rng, site, y, site_group, K, n_site_min, f_val):
    """Give each participant at most one held-in fold a(i), never the fold where its site is held out.

    A fold is eligible only if the participant's site keeps enough participants in the development pool so that,
    after the validation split, at least n_site_min training participants remain (conservative bound).
    """
    n = site.size
    n_sites = site_group.size
    site_n = np.bincount(site, minlength=n_sites)
    need = int(np.ceil(n_site_min / (1.0 - f_val))) + 1
    a = np.full(n, -1, dtype=int)
    count_site = np.zeros((n_sites, K), dtype=int)
    count_diag = np.zeros((2, K), dtype=int)
    for i in rng.permutation(n):
        s = site[i]
        g = site_group[s]
        eligible = [k for k in range(K) if k != g and site_n[s] - count_site[s, k] - 1 >= need]
        if not eligible:
            continue
        best_key, ties = None, []
        for k in eligible:
            key = (count_diag[y[i], k], count_site[s, k])
            if best_key is None or key < best_key:
                best_key, ties = key, [k]
            elif key == best_key:
                ties.append(k)
        k = ties[int(rng.integers(len(ties)))]
        a[i] = k
        count_site[s, k] += 1
        count_diag[y[i], k] += 1
    return a


def make_fold(rng, k, site, y, site_group, a, f_val):
    """Index sets for outer fold k."""
    group_of = site_group[site]
    held_out = np.flatnonzero(group_of == k)
    held_in = np.flatnonzero(a == k)
    rest = np.flatnonzero((group_of != k) & (a != k))
    strata = site[rest] * 2 + y[rest]
    val_parts = []
    for key in np.unique(strata):
        idx = rest[strata == key]
        n_val = int(round(f_val * idx.size))
        if n_val > 0:
            val_parts.append(rng.choice(idx, size=n_val, replace=False))
    val = np.sort(np.concatenate(val_parts)) if val_parts else np.array([], dtype=int)
    train = np.setdiff1d(rest, val)
    return {"train": train, "val": val, "held_in": held_in, "held_out": held_out}


def build_design(rng, site, y, K, n_site_min, f_val):
    n_sites = int(site.max()) + 1
    sizes = np.bincount(site, minlength=n_sites)
    pd_counts = np.bincount(site, weights=y, minlength=n_sites)
    site_group = group_sites(rng, sizes, pd_counts, K)
    a = assign_heldin(rng, site, y, site_group, K, n_site_min, f_val)
    folds = [make_fold(rng, k, site, y, site_group, a, f_val) for k in range(K)]
    return Design(K=K, site_group=site_group, a=a, folds=folds)
