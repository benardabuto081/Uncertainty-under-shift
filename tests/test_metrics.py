import numpy as np
import pytest

from implementation.simulation.metrics import (auroc_counts, pooled_auroc, pooled_region, pooled_selective,
                                               region_counts, region_thresholds, selective_counts)


def test_T6_auroc_classic_example():
    score = np.array([0.1, 0.4, 0.35, 0.8])
    err = np.array([0, 0, 1, 1])
    conc, pairs = auroc_counts(score, err)
    assert pairs == 4 and conc == 3.0           # 3 of 4 pairs concordant, hand-counted


def test_T6_auroc_all_ties_is_one_half():
    assert pooled_auroc([(np.zeros(6), np.array([1, 0, 1, 0, 0, 1]))]) == pytest.approx(0.5)


def test_T6_pooling_is_pair_weighted_not_fold_averaged():
    fold1 = (np.array([0.1, 0.2, 0.8, 0.9]), np.array([0, 0, 1, 1]))   # 4 pairs, AUROC 1
    fold2 = (np.array([0.9, 0.1]), np.array([0, 1]))                    # 1 pair, AUROC 0
    assert pooled_auroc([fold1, fold2]) == pytest.approx(4 / 5)


def test_T6_oracle_reaches_zero_risk_when_error_rate_at_most_one_minus_c():
    score = np.arange(10, dtype=float)
    err = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1, 1])          # e = 0.2, c = 0.8
    s = selective_counts(score, err, 0.8, np.random.default_rng(0))
    assert s["m"] == 8 and s["oracle_err"] == 0 and s["acc_err"] == 0


def test_T6_oracle_risk_matches_part1_arithmetic_for_e_035():
    score = np.arange(20, dtype=float)
    err = np.array([0] * 13 + [1] * 7)                       # e = 0.35, c = 0.8
    s = selective_counts(score, err, 0.8, np.random.default_rng(0))
    assert s["m"] == 16 and s["oracle_err"] == 3
    assert s["oracle_err"] / s["m"] == pytest.approx(0.1875)


def test_T6_capture_perfect_ranking_is_one():
    score = np.arange(10, dtype=float)
    err = np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 1])
    r = pooled_selective([(score, err)], 0.8, np.random.default_rng(0))
    assert r["R_all"] == pytest.approx(0.3) and r["R"] == pytest.approx(1 / 8)
    assert r["R_oracle"] == pytest.approx(1 / 8) and r["G"] == pytest.approx(1.0)


def test_T6_capture_worst_ranking_is_negative():
    score = np.arange(10, dtype=float)
    err = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0])           # errors look most certain
    r = pooled_selective([(score, err)], 0.8, np.random.default_rng(0))
    assert r["R"] == pytest.approx(3 / 8)
    assert r["G"] == pytest.approx((0.3 - 0.375) / (0.3 - 0.125))


def test_T6_capture_is_nan_when_no_errors():
    r = pooled_selective([(np.arange(10.0), np.zeros(10, dtype=int))], 0.8, np.random.default_rng(0))
    assert np.isnan(r["G"])


def test_T6_random_ranking_has_capture_near_zero_on_average():
    rng = np.random.default_rng(5)
    gs = []
    for _ in range(300):
        err = (rng.random(200) < 0.3).astype(int)
        gs.append(pooled_selective([(rng.random(200), err)], 0.8, rng)["G"])
    assert abs(np.nanmean(gs)) < 0.05


def test_ties_are_broken_by_seed_deterministically():
    score = np.zeros(10)
    err = np.array([1, 0, 1, 0, 0, 1, 0, 0, 0, 1])
    a = selective_counts(score, err, 0.5, np.random.default_rng(7))
    b = selective_counts(score, err, 0.5, np.random.default_rng(7))
    assert a == b and a["m"] == 5


def test_pooled_counts_not_averaged_rates():
    f1 = (np.arange(10.0), np.array([0] * 7 + [1] * 3))
    f2 = (np.arange(20.0), np.array([0] * 13 + [1] * 7))
    r = pooled_selective([f1, f2], 0.8, np.random.default_rng(0))
    assert r["n"] == 30 and r["E"] == 10 and r["R_all"] == pytest.approx(10 / 30)


def test_region_thresholds_and_counts():
    val_conf = np.linspace(0.5, 1.0, 101)
    val_mi = np.linspace(0.0, 0.5, 101)
    tau_c, tau_d = region_thresholds(val_conf, val_mi)
    assert tau_c == pytest.approx(0.75) and tau_d == pytest.approx(0.25)
    conf = np.array([0.9, 0.9, 0.6, 0.8])
    mi = np.array([0.1, 0.4, 0.1, 0.2])
    err = np.array([1, 1, 0, 0])
    c = region_counts(conf, mi, err, tau_c, tau_d)
    assert c == {"n": 4, "E": 2, "n_in_C": 2, "E_in_C": 1}
    p = pooled_region([c])
    assert p["pi"] == pytest.approx(0.5) and p["P_C"] == pytest.approx(0.5)
    assert p["P_err_given_C"] == pytest.approx(0.5) and p["lift"] == pytest.approx(1.0)
