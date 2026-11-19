import numpy as np
import pytest

from implementation.simulation.datagen import Scenario, make_dataset
from implementation.simulation.design import build_design

K = 5
N_SITE_MIN = 5
F_VAL = 0.2
SC = Scenario(n_sites=15, n_total=500)
SEEDS = range(5)


def _build(seed):
    rng = np.random.default_rng(seed)
    x, y, site, params = make_dataset(rng, SC)
    design = build_design(rng, site, y, K, N_SITE_MIN, F_VAL)
    return y, site, design


@pytest.mark.parametrize("seed", SEEDS)
def test_T1_no_participant_in_two_roles_within_a_fold(seed):
    y, site, d = _build(seed)
    n = y.size
    for f in d.folds:
        parts = [f["train"], f["val"], f["held_in"], f["held_out"]]
        joined = np.concatenate(parts)
        assert joined.size == np.unique(joined).size
        assert np.array_equal(np.sort(joined), np.arange(n))


@pytest.mark.parametrize("seed", SEEDS)
def test_T2_held_out_sites_absent_from_training_and_validation(seed):
    y, site, d = _build(seed)
    for f in d.folds:
        out_sites = set(site[f["held_out"]])
        assert out_sites.isdisjoint(set(site[f["train"]]))
        assert out_sites.isdisjoint(set(site[f["val"]]))
        assert out_sites.isdisjoint(set(site[f["held_in"]]))


@pytest.mark.parametrize("seed", SEEDS)
def test_T3_roles_and_reconciliation(seed):
    y, site, d = _build(seed)
    n = y.size
    out_count = np.zeros(n, dtype=int)
    in_count = np.zeros(n, dtype=int)
    for f in d.folds:
        out_count[f["held_out"]] += 1
        in_count[f["held_in"]] += 1
    assert (out_count == 1).all()                     # (a) exactly one held-out prediction each
    assert (in_count <= 1).all()                      # (a) no more than one held-in prediction
    assert np.array_equal(d.a >= 0, in_count == 1)    # (b)/(c) paired iff an eligible held-in fold exists
    paired = int((in_count == 1).sum())
    without = int((in_count == 0).sum())
    assert n == paired + without                      # (d) counts reconcile


@pytest.mark.parametrize("seed", SEEDS)
def test_T4_held_in_fold_never_equals_own_site_group(seed):
    y, site, d = _build(seed)
    assigned = np.flatnonzero(d.a >= 0)
    assert (d.a[assigned] != d.site_group[site[assigned]]).all()


@pytest.mark.parametrize("seed", SEEDS)
def test_T5_site_keeps_enough_training_participants(seed):
    y, site, d = _build(seed)
    n_sites = int(site.max()) + 1
    for f in d.folds:
        train_counts = np.bincount(site[f["train"]], minlength=n_sites)
        for i in f["held_in"]:
            assert train_counts[site[i]] >= N_SITE_MIN


def test_design_is_deterministic_for_a_seed():
    y1, site1, d1 = _build(3)
    y2, site2, d2 = _build(3)
    assert np.array_equal(d1.a, d2.a)
    assert np.array_equal(d1.site_group, d2.site_group)
