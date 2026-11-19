import numpy as np
from scipy.stats import mannwhitneyu

from implementation.simulation.datagen import Scenario, make_dataset


def test_delta_is_zero_at_chance_level():
    assert Scenario(target_auroc=0.5).delta == 0.0


def test_target_auroc_is_reached_without_site_structure():
    sc = Scenario(n_sites=1, n_total=40000, size_sigma=0.0, min_site_size=1, prev_sigma=0.0,
                  site_signal_sd=0.0, fingerprint_sd=0.0, target_auroc=0.70)
    rng = np.random.default_rng(1)
    x, y, site, params = make_dataset(rng, sc)
    score = x[:, :sc.d_signal].sum(axis=1)
    u = mannwhitneyu(score[y == 1], score[y == 0]).statistic
    auc = u / ((y == 1).sum() * (y == 0).sum())
    assert abs(auc - 0.70) < 0.01
