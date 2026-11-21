import csv
import math

import numpy as np

from implementation.simulation.datagen import Scenario
from implementation.simulation.inference import p3_jackknife_sites
from implementation.simulation.learner import LearnerConfig
from implementation.simulation.procedures import all_procedures, jackknife_interval
from implementation.simulation.runner import RunConfig, build_grid, run_grid, run_replicate

TINY = RunConfig(K=4, M=3, K_in=3, B=30, m_truth=3, n_new_sites=20, learner=LearnerConfig(max_epochs=20, patience=4))
SC = Scenario(n_sites=12, n_total=420, prev_sigma=0.5, fingerprint_sd=1.0)


def test_grid_has_72_unique_scenarios():
    g = build_grid()
    assert len(g) == 72 and len({s.name for s in g}) == 72


def test_jackknife_interval_matches_p3_function():
    rng = np.random.default_rng(0)
    S, m = 10, 6
    site = np.repeat(np.arange(S), m)
    x = rng.standard_normal(S * m)
    stat = lambda idx: float(x[idx].mean())
    theta = stat(np.arange(S * m))
    a = p3_jackknife_sites(stat, theta, site)
    vals = [stat(np.flatnonzero(site != s)) for s in range(S)]
    b = jackknife_interval(theta, vals)
    assert a["lo"] == b["lo"] and a["hi"] == b["hi"] and a["p"] == b["p"]


def test_replicate_row_is_complete_and_deterministic():
    r1 = run_replicate(SC, 0, 0, 123, TINY)
    r2 = run_replicate(SC, 0, 0, 123, TINY)
    timing = {"t_pipeline", "t_gate", "t_infer", "t_truth"}
    for key in r1:
        if key in timing:
            continue
        a, b = r1[key], r2[key]
        assert (isinstance(a, float) and math.isnan(a) and math.isnan(b)) or a == b, key
    for p in ("P1", "P2", "P3"):
        for k in ("D1", "D2", "D3"):
            for suffix in ("lo", "hi", "p", "holm", "cover"):
                assert f"{p}_{k}_{suffix}" in r1
        assert f"gate_L_{p}" in r1
    assert np.isfinite(r1["theta_D1"]) and np.isfinite(r1["truth_D1"]) and np.isfinite(r1["gate_theta"])
    assert 0.0 <= r1["frac_paired"] <= 1.0


def test_run_grid_writes_rows_and_resumes(tmp_path):
    out = str(tmp_path / "res.csv")
    n1 = run_grid([SC], [0], 2, out, TINY, base_seed=5, workers=1)
    n2 = run_grid([SC], [0], 2, out, TINY, base_seed=5, workers=1)       # nothing left to do
    n3 = run_grid([SC], [0], 3, out, TINY, base_seed=5, workers=1)       # one new replicate
    assert (n1, n2, n3) == (2, 0, 1)
    with open(out, newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 3 and sorted(int(r["rep"]) for r in rows) == [0, 1, 2]


def test_all_procedures_returns_three_estimands_with_three_procedures():
    from implementation.simulation.datagen import make_dataset
    from implementation.simulation.design import build_design
    from implementation.simulation.pipeline import run_outer
    rng = np.random.default_rng(2)
    x, y, site, params = make_dataset(rng, SC)
    design = build_design(rng, site, y, 4, 5, 0.2)
    rec = run_outer(x, y, site, design, 3, 9, LearnerConfig(max_epochs=20, patience=4))
    theta, out = all_procedures(rec, 30, np.random.default_rng(4))
    assert set(out) == {"D1", "D2", "D3"}
    for k in out:
        assert set(out[k]) == {"P1", "P2", "P3"}
        assert out[k]["P3"]["n_used"] == int(np.unique(site).size)
