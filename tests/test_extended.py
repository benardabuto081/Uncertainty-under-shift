import math

import numpy as np
import pandas as pd

from implementation.simulation.datagen import Scenario, make_dataset
from implementation.simulation.design import build_design
from implementation.simulation.inference import bootstrap_replicates, p3_jackknife_sites, site_resample, two_stage_resample
from implementation.simulation.learner import LearnerConfig
from implementation.simulation.pipeline import run_outer
from implementation.simulation.procedures import all_procedures
from implementation.simulation.runner import RunConfig, run_replicate
from implementation.simulation.summarise import coverage_table

TINY = RunConfig(K=4, M=3, K_in=3, B=30, m_truth=3, n_new_sites=20, extended=True,
                 learner=LearnerConfig(max_epochs=20, patience=4))
SC = Scenario(n_sites=12, n_total=420, prev_sigma=0.5, fingerprint_sd=1.0)


def test_site_resample_keeps_whole_sites():
    site = np.repeat(np.arange(6), [3, 5, 4, 6, 2, 7])
    rng = np.random.default_rng(0)
    for _ in range(30):
        idx = site_resample(rng, site)
        for s in np.unique(site[idx]):
            assert (site[idx] == s).sum() % (site == s).sum() == 0
        # participants of a drawn site appear a whole number of times, each participant equally often
        for s in np.unique(site[idx]):
            counts = np.bincount(idx[site[idx] == s], minlength=site.size)[site == s]
            assert counts.min() == counts.max() and counts.min() >= 1


def test_two_stage_overstates_and_site_only_matches_jackknife():
    rng = np.random.default_rng(2)
    S, m = 15, 10
    site = np.repeat(np.arange(S), m)
    x = rng.standard_normal(S * m) + np.repeat(rng.standard_normal(S), m)
    stat = lambda idx: float(x[idx].mean())
    theta = stat(np.arange(S * m))
    se_two = bootstrap_replicates(stat, site, 3000, np.random.default_rng(3)).std(ddof=1)
    se_site = bootstrap_replicates(stat, site, 3000, np.random.default_rng(3), resampler=site_resample).std(ddof=1)
    jk = p3_jackknife_sites(stat, theta, site)
    from scipy.stats import t
    se_jk = (jk["hi"] - jk["lo"]) / 2 / t.ppf(0.975, S - 1)
    assert se_two > se_site                                  # double resampling inflates the variance
    assert 0.85 < se_site / se_jk < 1.05                     # site-only bootstrap is close to the jackknife (factor sqrt((S-1)/S))


def test_extended_procedures_add_keys_and_leave_standard_results_unchanged():
    rng = np.random.default_rng(2)
    x, y, site, params = make_dataset(rng, SC)
    design = build_design(rng, site, y, 4, 5, 0.2)
    rec = run_outer(x, y, site, design, 3, 9, LearnerConfig(max_epochs=20, patience=4))
    _, base = all_procedures(rec, 30, np.random.default_rng(4))
    _, ext = all_procedures(rec, 30, np.random.default_rng(4), extended=True)
    for k in ("D1", "D2", "D3"):
        assert set(ext[k]) == {"P1", "P1b", "P2", "P2b", "P3"} and set(base[k]) == {"P1", "P2", "P3"}
        for p in ("P1", "P2", "P3"):
            for key in ("lo", "hi", "p"):
                a, b = base[k][p][key], ext[k][p][key]
                assert (math.isnan(a) and math.isnan(b)) or a == b


def test_extended_replicate_has_new_columns_and_default_does_not():
    r = run_replicate(SC, 0, 0, 5, TINY)
    for suffix in ("lo", "hi", "p", "holm", "cover"):
        assert f"P1b_D1_{suffix}" in r and f"P2b_D2_{suffix}" in r
    assert "gate_L_P1b" in r and "gate_L_P2b" in r
    plain = run_replicate(SC, 0, 0, 5, RunConfig(K=4, M=3, K_in=3, B=30, m_truth=3, n_new_sites=20,
                                                 learner=LearnerConfig(max_epochs=20, patience=4)))
    assert "P1b_D1_lo" not in plain and "gate_L_P1b" not in plain


def test_summary_autodetects_procedures():
    r = run_replicate(SC, 0, 0, 5, TINY)
    df = pd.DataFrame([r, {**r, "rep": 1}])
    assert {"P1", "P1b", "P2", "P2b", "P3"} == set(coverage_table(df).procedure)
