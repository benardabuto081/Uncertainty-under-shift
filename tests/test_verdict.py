import numpy as np
import pandas as pd

from implementation.simulation.datagen import Scenario
from implementation.simulation.endpoints import run_endpoint_grid
from implementation.simulation.learner import LearnerConfig
from implementation.simulation.runner import RunConfig, run_grid
from implementation.simulation.verdict import (cell_coverage, coverage_by_sites, endpoint_verdict, family_error_null,
                                               report, screening_table)

PROCS = ("P1", "P1b", "P2", "P2b", "P3")


def _fake(n=100):
    rng = np.random.default_rng(0)
    rows = []
    for name, S, null in (("core_a_null", 10, True), ("core_b_strong", 20, False)):
        for i in range(n):
            r = {"sc_name": name, "sc_n_sites": S, "gate_theta": 0.6, "gamma_true_outer": 0.58}
            for k in ("D1", "D2", "D3"):
                r[f"truth_{k}"] = 0.0 if null else 0.05
                for p in PROCS:
                    good = p != "P1b" or S != 10                      # P1b deliberately under-covers at S = 10
                    r[f"{p}_{k}_cover"] = float(rng.random() < (0.95 if good else 0.80))
                    r[f"{p}_{k}_lo"], r[f"{p}_{k}_hi"] = -0.1, 0.1
                    r[f"{p}_{k}_holm"] = 0.5
            for p in PROCS:
                r[f"gate_L_{p}"] = 0.55
            rows.append(r)
    return pd.DataFrame(rows)


def test_screening_flags_the_deliberately_bad_procedure():
    scr = screening_table(cell_coverage(_fake()))
    bad = scr[(scr.procedure == "P1b")]
    assert (bad.cells_clearly_below >= 1).all()
    good = scr[(scr.procedure == "P3")]
    assert (good.cells_clearly_below == 0).all()


def test_coverage_by_sites_and_null_family_error():
    cs = coverage_by_sites(_fake())
    assert set(cs.S) == {10, 20}
    fe = family_error_null(_fake())
    assert (fe.fwer_pooled == 0.0).all() and fe["meets_0.06"].all()


def test_report_runs_end_to_end_on_tiny_simulation_output(tmp_path):
    tiny = RunConfig(K=4, M=3, K_in=3, B=30, m_truth=3, n_new_sites=20, extended=True,
                     learner=LearnerConfig(max_epochs=20, patience=4))
    scen = [Scenario(name="core_x_null", n_sites=12, n_total=420, prev_sigma=0.0, fingerprint_sd=0.0, site_signal_sd=0.0),
            Scenario(name="core_y_strong", n_sites=12, n_total=420, prev_sigma=1.0, fingerprint_sd=1.5, site_signal_sd=0.3)]
    core = str(tmp_path / "core.csv")
    ep = str(tmp_path / "ep.csv")
    run_grid(scen, [0, 1], 3, core, tiny, base_seed=1)
    run_endpoint_grid(scen, [0, 1], 3, ep, tiny, base_seed=1)
    text = report(core, ep)
    for marker in ("[1] SCREENING", "[2a] COVERAGE", "[3] HOLM", "[5b] GATE", "[6] H2 ENDPOINT"):
        assert marker in text
    assert len(endpoint_verdict(pd.read_csv(ep))) == 5
