import numpy as np
import pandas as pd

from implementation.simulation.summarise import coverage_table, gate_table, holm_table


def _fake():
    n = 10
    d = {"sc_name": ["a"] * n, "gate_theta": [0.7] * n, "gamma_true_outer": [0.65] * n}
    for k in ("D1", "D2", "D3"):
        d[f"theta_{k}"] = [0.1] * n
        d[f"truth_{k}"] = [0.08] * n
        for p in ("P1", "P2", "P3"):
            d[f"{p}_{k}_cover"] = [1.0] * 9 + [0.0]
            d[f"{p}_{k}_lo"] = [0.0] * n
            d[f"{p}_{k}_hi"] = [0.2] * n
            d[f"{p}_{k}_holm"] = [0.01] * 5 + [0.5] * 5
    for p in ("P1", "P2", "P3"):
        d[f"gate_L_{p}"] = [0.56] * 6 + [0.45] * 4
    return pd.DataFrame(d)


def test_coverage_table_values():
    t = coverage_table(_fake())
    r = t[(t.estimand == "D1") & (t.procedure == "P1")].iloc[0]
    assert r.coverage == 0.9 and np.isclose(r.median_width, 0.2) and np.isclose(r.bias, 0.02)
    assert np.isclose(r.coverage_mcse, np.sqrt(0.9 * 0.1 / 10))


def test_holm_and_gate_tables():
    h = holm_table(_fake())
    assert np.isclose(h[(h.estimand == "D2") & (h.procedure == "P3")].reject_rate.iloc[0], 0.5)
    g = gate_table(_fake())
    assert np.isclose(g[(g.procedure == "P1") & (g.delta == 0.0)].pass_rate.iloc[0], 0.6)
    assert np.isclose(g[(g.procedure == "P1") & (g.delta == 0.05)].pass_rate.iloc[0], 0.6)
    assert np.isclose(g[(g.procedure == "P1") & (g.delta == 0.10)].pass_rate.iloc[0], 0.0)
