import numpy as np
import pytest

from implementation.simulation.datagen import Scenario, make_dataset
from implementation.simulation.design import build_design
from implementation.simulation.inference import (bootstrap_replicates, estimands, holm_adjust, holm_reject,
                                                 p1_percentile, p2_bootstrap_se_t, p3_jackknife_sites,
                                                 two_stage_resample)
from implementation.simulation.pipeline import Records, run_outer
from implementation.simulation.learner import LearnerConfig


def _toy_records():
    K = 2
    nan = np.nan
    return Records(
        K=K, site=np.array([0, 0, 0, 0, 1, 1, 1, 1]), y=np.zeros(8, dtype=int),
        out_fold=np.array([0, 0, 0, 0, 1, 1, 1, 1]),
        out_u=np.array([0.1, 0.9, 0.2, 0.8, 0.5, 0.5, 0.5, 0.5]),
        out_mi=np.zeros(8), out_conf=np.full(8, 0.9),
        out_err=np.array([0, 1, 0, 1, 1, 0, 1, 0]),
        in_fold=np.array([1, 1, 1, -1, 0, 0, 0, -1]),
        in_u=np.array([0.3, 0.7, 0.2, nan, 0.9, 0.1, 0.4, nan]),
        in_mi=np.zeros(8), in_conf=np.full(8, 0.9),
        in_err=np.array([0, 1, 0, 0, 1, 0, 0, 0]),
        tau_c=np.array([0.7, 0.7]), tau_d=np.array([0.1, 0.1]))


def test_toy_D1_hand_computed():
    est = estimands(_toy_records(), c=0.8)
    assert est["auroc_out"] == pytest.approx(0.75)      # (4 + 2) / (4 + 4) concordant pairs
    assert est["auroc_in"] == pytest.approx(1.0)        # (2 + 2) / (2 + 2)
    assert est["D1"] == pytest.approx(0.25)


def test_toy_D1_paired_only_subset():
    est = estimands(_toy_records(), c=0.8, paired_only=True)
    assert est["auroc_out"] == pytest.approx(0.75) and est["D1"] == pytest.approx(0.25)


def test_estimands_are_deterministic_for_a_tie_seed():
    a = estimands(_toy_records(), c=0.8, tie_seed=3)
    b = estimands(_toy_records(), c=0.8, tie_seed=3)
    assert a == b or all((np.isnan(a[k]) and np.isnan(b[k])) or a[k] == b[k] for k in a)


def test_two_stage_resample_draws_from_drawn_sites_only():
    site = np.repeat(np.arange(6), [3, 5, 4, 6, 2, 7])
    rng = np.random.default_rng(0)
    for _ in range(20):
        idx = two_stage_resample(rng, site)
        drawn = np.unique(site[idx])
        for s in drawn:
            assert (site[idx] == s).sum() % (site == s).sum() == 0   # whole multiples of the site size
        assert idx.min() >= 0 and idx.max() < site.size


def test_jackknife_se_matches_analytic_for_equal_sites():
    rng = np.random.default_rng(1)
    S, m = 12, 8
    site = np.repeat(np.arange(S), m)
    x = rng.standard_normal(S * m)
    stat = lambda idx: float(x[idx].mean())
    out = p3_jackknife_sites(stat, stat(np.arange(S * m)), site)
    site_means = x.reshape(S, m).mean(axis=1)
    se_analytic = np.sqrt(site_means.var(ddof=1) / S)
    half = (out["hi"] - out["lo"]) / 2
    from scipy.stats import t
    assert half == pytest.approx(t.ppf(0.975, S - 1) * se_analytic, rel=1e-9)


def test_bootstrap_se_is_close_to_jackknife_se():
    rng = np.random.default_rng(2)
    S, m = 15, 10
    site = np.repeat(np.arange(S), m)
    x = rng.standard_normal(S * m) + np.repeat(rng.standard_normal(S), m)
    stat = lambda idx: float(x[idx].mean())
    theta = stat(np.arange(S * m))
    reps = bootstrap_replicates(stat, site, 1500, np.random.default_rng(3))
    se_boot = reps.std(ddof=1)
    jk = p3_jackknife_sites(stat, theta, site)
    from scipy.stats import t
    se_jk = (jk["hi"] - jk["lo"]) / 2 / t.ppf(0.975, S - 1)
    assert 0.7 < se_boot / se_jk < 1.4


def test_percentile_interval_contains_theta_and_p_small_when_far_from_zero():
    reps = np.random.default_rng(4).normal(0.5, 0.05, 2000)
    out = p1_percentile(0.5, reps)
    assert out["lo"] < 0.5 < out["hi"] and out["p"] < 0.01
    out2 = p2_bootstrap_se_t(0.5, reps, n_sites=15)
    assert out2["lo"] < 0.5 < out2["hi"] and out2["p"] < 0.01


def test_procedures_return_nan_when_estimate_undefined():
    assert np.isnan(p1_percentile(np.nan, np.array([0.1] * 50))["lo"])


def test_holm_adjusted_values_and_rejections():
    adj = holm_adjust([0.01, 0.03, 0.04])
    assert adj == pytest.approx([0.03, 0.06, 0.06])
    assert holm_reject([0.01, 0.03, 0.04]).tolist() == [True, False, False]
    assert holm_reject([0.001, 0.002, 0.003]).tolist() == [True, True, True]


def test_pipeline_records_integration_small():
    sc = Scenario(n_sites=12, n_total=420)
    rng = np.random.default_rng(10)
    x, y, site, params = make_dataset(rng, sc)
    design = build_design(rng, site, y, 4, 5, 0.2)
    rec = run_outer(x, y, site, design, M=3, master_seed=99, cfg=LearnerConfig(max_epochs=30, patience=5))
    n = y.size
    assert np.isfinite(rec.out_u).all()                                    # every participant has a held-out prediction
    assert np.array_equal(rec.out_fold, design.site_group[site])
    assigned = rec.in_fold >= 0
    assert np.isfinite(rec.in_u[assigned]).all() and np.isnan(rec.in_u[~assigned]).all()
    assert np.array_equal(rec.in_fold[assigned], design.a[assigned])
    est = estimands(rec, c=0.8)
    assert np.isfinite(est["D1"]) and 0 <= est["auroc_in"] <= 1 and 0 <= est["auroc_out"] <= 1
    again = run_outer(x, y, site, design, M=3, master_seed=99, cfg=LearnerConfig(max_epochs=30, patience=5))
    assert np.array_equal(rec.out_u, again.out_u)                          # deterministic given the seed
