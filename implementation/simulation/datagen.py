"""Synthetic data generator for the Stage S-I simulation. No real data are used."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm


@dataclass(frozen=True)
class Scenario:
    name: str = "base"
    n_sites: int = 20
    n_total: int = 800
    size_sigma: float = 1.0          # log-normal sd of site sizes (imbalance)
    min_site_size: int = 6
    base_pd_fraction: float = 0.5
    prev_sigma: float = 0.5          # sd of site-level logit prevalence
    d_signal: int = 4
    d_fingerprint: int = 6
    target_auroc: float = 0.70       # AUROC of the ideal linear rule on signal dims, no site shift
    site_signal_sd: float = 0.3      # site shift on signal dims
    fingerprint_sd: float = 1.0      # site fingerprint magnitude

    @property
    def delta(self) -> float:
        """Per-dimension class mean separation giving target_auroc for the ideal linear rule."""
        return float(np.sqrt(2.0) * norm.ppf(self.target_auroc) / np.sqrt(self.d_signal))


@dataclass(frozen=True)
class SiteParams:
    sizes: np.ndarray
    prevalence: np.ndarray
    fingerprint: np.ndarray
    signal_shift: np.ndarray


def draw_site_params(rng: np.random.Generator, sc: Scenario) -> SiteParams:
    raw = rng.lognormal(0.0, sc.size_sigma, sc.n_sites)
    sizes = np.maximum(sc.min_site_size, np.round(raw / raw.sum() * sc.n_total)).astype(int)
    prev = expit(logit(sc.base_pd_fraction) + sc.prev_sigma * rng.standard_normal(sc.n_sites))
    fingerprint = sc.fingerprint_sd * rng.standard_normal((sc.n_sites, sc.d_fingerprint))
    shift = sc.site_signal_sd * rng.standard_normal((sc.n_sites, sc.d_signal))
    return SiteParams(sizes, prev, fingerprint, shift)


def draw_participants(rng: np.random.Generator, sc: Scenario, params: SiteParams, site_idx: np.ndarray):
    """Draw participants at the given sites (site_idx has one entry per participant)."""
    n = site_idx.size
    y = (rng.random(n) < params.prevalence[site_idx]).astype(int)
    signal = ((2 * y - 1) * sc.delta / 2.0)[:, None] + params.signal_shift[site_idx] \
        + rng.standard_normal((n, sc.d_signal))
    fp = params.fingerprint[site_idx] + rng.standard_normal((n, sc.d_fingerprint))
    return np.hstack([signal, fp]), y


def make_dataset(rng: np.random.Generator, sc: Scenario):
    """Return features x, labels y, site index per participant, and the site parameters."""
    params = draw_site_params(rng, sc)
    site = np.repeat(np.arange(sc.n_sites), params.sizes)
    x, y = draw_participants(rng, sc, params, site)
    return x, y, site, params
