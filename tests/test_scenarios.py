import csv

import numpy as np
import pytest

from implementation.simulation.datagen import Scenario, make_dataset
from implementation.simulation.learner import LearnerConfig
from implementation.simulation.runner import RunConfig, power_scenarios, run_grid, shortcut_scenarios


def test_existing_scenarios_keep_their_random_stream():
    # reference values recorded from the generator before the shortcut option existed
    ref = {0: (-110.13223567519242, 393, (803, 10)), 7: (-629.3133490643346, 350, (799, 10))}
    for seed, (xsum, ysum, shape) in ref.items():
        x, y, site, params = make_dataset(np.random.default_rng(seed), Scenario())
        assert x.shape == shape and int(y.sum()) == ysum
        assert float(x.sum()) == pytest.approx(xsum, rel=1e-12)
        assert params.shortcut_sign is None


def test_shortcut_block_has_site_specific_sign():
    sc = Scenario(n_sites=30, n_total=3000, shortcut_strength=3.0, shortcut_flip_prob=0.4, size_sigma=0.3)
    x, y, site, params = make_dataset(np.random.default_rng(1), sc)
    assert x.shape[1] == sc.d_signal + sc.d_fingerprint + sc.d_shortcut
    z = x[:, -sc.d_shortcut:].mean(axis=1)
    agree = 0
    for s in range(sc.n_sites):
        m = site == s
        if m.sum() < 10 or len(np.unique(y[m])) < 2:
            continue
        corr = np.corrcoef(z[m], 2 * y[m] - 1)[0, 1]
        agree += int(np.sign(corr) == params.shortcut_sign[s])
    assert agree >= 0.9 * sc.n_sites
    assert (params.shortcut_sign == -1).any() and (params.shortcut_sign == 1).any()


def test_new_scenario_sets_are_well_formed():
    p, s = power_scenarios(), shortcut_scenarios()
    assert len(p) == 5 and len(s) == 4
    assert len({sc.name for sc in p + s}) == 9
    assert all(sc.name.endswith("_shortcut") and sc.shortcut_strength > 0 for sc in s)


def test_run_grid_uses_replicate_first_order(tmp_path):
    tiny = RunConfig(K=4, M=3, K_in=3, B=20, m_truth=3, n_new_sites=20, learner=LearnerConfig(max_epochs=15, patience=3))
    scen = [Scenario(name="core_a_null", n_sites=12, n_total=420), Scenario(name="core_b_strong", n_sites=12, n_total=420)]
    out = str(tmp_path / "o.csv")
    run_grid(scen, [0, 1], 2, out, tiny, base_seed=1, workers=1)
    with open(out, newline="") as fh:
        order = [(int(r["scenario_index"]), int(r["rep"])) for r in csv.DictReader(fh)]
    assert order == [(0, 0), (1, 0), (0, 1), (1, 1)]
