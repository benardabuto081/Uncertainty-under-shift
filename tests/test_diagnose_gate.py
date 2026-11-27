import numpy as np
import pandas as pd
import pytest
from scipy.stats import t

from implementation.simulation.diagnose import error_diagnostics
from implementation.simulation.gate_curve import implied_lower_bound, pass_curve


def test_implied_lower_bound_matches_known_values():
    S = 20
    se = 0.05
    theta = 0.62
    L95 = theta - t.ppf(0.95, S - 1) * se
    assert implied_lower_bound(theta, L95, S, 0.05) == pytest.approx(L95)
    assert implied_lower_bound(theta, L95, S, 0.10) == pytest.approx(theta - t.ppf(0.90, S - 1) * se)
    assert implied_lower_bound(theta, L95, S, 0.20) > implied_lower_bound(theta, L95, S, 0.05)


def test_pass_curve_counts_and_rates():
    S, se = 20, 0.05
    rows = []
    for true, theta in ((0.52, 0.53), (0.52, 0.53), (0.68, 0.70), (0.68, 0.62)):
        rows.append({"gate_theta": theta, "gate_L_P2": theta - t.ppf(0.95, S - 1) * se, "gate_S_eval": S, "gamma_true_outer": true})
    tab = pass_curve(pd.DataFrame(rows), alphas=(0.05,), deltas=(0.05,))      # threshold 0.55
    low = tab[tab.true_outer_auroc == "<0.55"].iloc[0]
    high = tab[tab.true_outer_auroc == "0.65-0.70"].iloc[0]
    assert low.n == 2 and low.pass_rate == 0.0                      # lower bound 0.53 - 1.729 * 0.05 = 0.444 < 0.55
    assert high.n == 2 and high.pass_rate == 0.5                    # 0.70 gives 0.614 > 0.55 (pass); 0.62 gives 0.534 < 0.55 (fail)


def test_error_diagnostics_detects_matching_variance():
    rng = np.random.default_rng(0)
    n, S = 400, 20
    crit = t.ppf(0.975, S - 1)
    rows = []
    for _ in range(n):
        e = {"sc_name": "x", "sc_n_sites": S}
        for k in ("D1", "D2", "D3"):
            truth = 0.1
            est = truth + rng.normal(0, 0.05)
            e[f"truth_{k}"], e[f"theta_{k}"] = truth, est
            e[f"P2_{k}_lo"], e[f"P2_{k}_hi"] = est - crit * 0.05, est + crit * 0.05
            e[f"P2_{k}_cover"] = float(est - crit * 0.05 <= truth <= est + crit * 0.05)
        rows.append(e)
    d = error_diagnostics(pd.DataFrame(rows))
    assert len(d) == 3
    assert (d.se_over_sd.between(0.85, 1.15)).all() and (d.bias_over_sd.abs() < 0.2).all()
