import math

import numpy as np
import pandas as pd
import pytest

from implementation.simulation.datagen import Scenario
from implementation.simulation.endpoints import (ENDPOINTS, pooled_aurc_capture, run_endpoint_grid,
                                                 run_endpoint_replicate, summarise_endpoints)
from implementation.simulation.learner import LearnerConfig
from implementation.simulation.runner import RunConfig

TINY = RunConfig(K=4, M=3, K_in=3, B=30, m_truth=3, n_new_sites=20, learner=LearnerConfig(max_epochs=20, patience=4))
SC = Scenario(n_sites=12, n_total=420, prev_sigma=0.5, fingerprint_sd=1.0)


def test_aurc_capture_hand_computed():
    rng = np.random.default_rng(0)
    best = (np.array([0.1, 0.2, 0.3, 0.4]), np.array([0, 0, 1, 1]))     # errors ranked last: oracle ordering
    worst = (np.array([0.1, 0.2, 0.3, 0.4]), np.array([1, 1, 0, 0]))    # errors ranked first
    assert pooled_aurc_capture([best], rng) == pytest.approx(1.0)
    assert pooled_aurc_capture([worst], rng) == pytest.approx(-1.0)     # AURC 0.79167 vs oracle 0.20833, R_all 0.5


def test_aurc_capture_random_ranking_is_near_zero_and_nan_without_errors():
    rng = np.random.default_rng(1)
    gs = [pooled_aurc_capture([(rng.random(150), (rng.random(150) < 0.3).astype(int))], rng) for _ in range(300)]
    assert abs(np.nanmean(gs)) < 0.05
    assert math.isnan(pooled_aurc_capture([(np.arange(5.0), np.zeros(5, dtype=int))], rng))


def test_endpoint_replicate_is_complete_and_deterministic():
    a = run_endpoint_replicate(SC, 0, 0, 77, TINY)
    b = run_endpoint_replicate(SC, 0, 0, 77, TINY)
    for e in ENDPOINTS:
        for suffix in ("lo", "hi", "cover"):
            assert f"{e}_{suffix}" in a
        assert f"theta_{e}" in a and f"truth_{e}" in a
    for key in a:
        x, y = a[key], b[key]
        assert (isinstance(x, float) and math.isnan(x) and math.isnan(y)) or x == y, key


def test_endpoint_grid_resumes_and_summary_shape(tmp_path):
    out = str(tmp_path / "e.csv")
    assert run_endpoint_grid([SC], [0], 2, out, TINY, base_seed=3) == 2
    assert run_endpoint_grid([SC], [0], 2, out, TINY, base_seed=3) == 0
    tab = summarise_endpoints(pd.read_csv(out))
    assert set(tab.endpoint) == set(ENDPOINTS) and len(tab) == len(ENDPOINTS)
