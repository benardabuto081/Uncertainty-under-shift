"""Diagnostics on simulation output: is under-coverage caused by bias in the estimator or by a variance that the interval underestimates?

For each scenario and estimand: bias (mean of estimate minus conditional truth), SD of the error, the mean standard error implied by the P2 interval
(half-width divided by the t critical value on S - 1 degrees of freedom), their ratio (1.0 means the interval's variance matches the real error spread),
and the P2 coverage. A ratio well below 1 points to underestimated variance; a large bias relative to the SD points to estimator bias.
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from scipy.stats import t as t_dist

EST = ("D1", "D2", "D3")


def error_diagnostics(df, proc="P2"):
    rows = []
    for (name, S), g in df.groupby(["sc_name", "sc_n_sites"]):
        crit = t_dist.ppf(0.975, int(S) - 1)
        for k in EST:
            err = (g[f"theta_{k}"] - g[f"truth_{k}"]).dropna()
            half = ((g[f"{proc}_{k}_hi"] - g[f"{proc}_{k}_lo"]) / 2).dropna()
            if err.size < 3 or half.empty:
                continue
            se_hat = float(half.mean() / crit)
            sd = float(err.std(ddof=1))
            rows.append({"scenario": name, "estimand": k, "n": int(err.size), "bias": float(err.mean()), "sd_error": sd,
                         "mean_se_P2": se_hat, "se_over_sd": se_hat / sd if sd > 0 else np.nan,
                         "bias_over_sd": float(err.mean()) / sd if sd > 0 else np.nan,
                         "coverage_P2": float(g[f"{proc}_{k}_cover"].mean())})
    return pd.DataFrame(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+")
    a = ap.parse_args(argv)
    df = pd.concat([pd.read_csv(p) for p in a.csv], ignore_index=True)
    pd.set_option("display.width", 220, "display.max_columns", 30, "display.float_format", lambda v: f"{v:.3f}")
    print(error_diagnostics(df).to_string(index=False))


if __name__ == "__main__":
    main()
