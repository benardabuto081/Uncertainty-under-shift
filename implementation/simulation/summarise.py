"""Summaries of simulation output (specification section 9, tables T-A to T-D). Reads the replicate CSV written by the runner."""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

ALL_PROCS = ("P1", "P1b", "P2", "P2b", "P3")


def _procs(df):
    """Procedures present in the results file (older files have P1 to P3 only)."""
    return tuple(p for p in ALL_PROCS if f"{p}_D1_cover" in df.columns)
EST = ("D1", "D2", "D3")


def _mc_se(p, n):
    return np.sqrt(p * (1 - p) / n) if n > 0 else np.nan


def coverage_table(df, by="sc_name"):
    """T-A: empirical coverage (with Monte Carlo SE), median width and bias, by scenario, estimand and procedure."""
    rows = []
    for name, g in df.groupby(by):
        for k in EST:
            bias = (g[f"theta_{k}"] - g[f"truth_{k}"]).mean()
            for p in _procs(df):
                cov = g[f"{p}_{k}_cover"].dropna()
                width = (g[f"{p}_{k}_hi"] - g[f"{p}_{k}_lo"]).dropna()
                rows.append({by: name, "estimand": k, "procedure": p, "n_valid": int(cov.size), "coverage": cov.mean() if cov.size else np.nan,
                             "coverage_mcse": _mc_se(cov.mean(), cov.size) if cov.size else np.nan,
                             "median_width": width.median() if width.size else np.nan, "bias": bias})
    return pd.DataFrame(rows)


def holm_table(df, by="sc_name", alpha=0.05):
    """T-B: rejection rate of the Holm family per estimand and procedure (type I error in null scenarios, power otherwise)."""
    rows = []
    for name, g in df.groupby(by):
        for p in _procs(df):
            for k in EST:
                adj = g[f"{p}_{k}_holm"].dropna()
                rows.append({by: name, "procedure": p, "estimand": k, "n_valid": int(adj.size),
                             "reject_rate": float((adj <= alpha).mean()) if adj.size else np.nan,
                             "mean_truth": g[f"truth_{k}"].mean()})
    return pd.DataFrame(rows)


def gate_table(df, deltas=(0.0, 0.05, 0.10), by="sc_name"):
    """T-D: gate statistic versus the true held-out AUROC of the outer ensembles, and pass rates for several delta values."""
    rows = []
    for name, g in df.groupby(by):
        for p in _procs(df):
            lb = g[f"gate_L_{p}"]
            for d in deltas:
                valid = lb.notna()
                rows.append({by: name, "procedure": p, "delta": d, "pass_rate": float((lb[valid] > 0.5 + d).mean()) if valid.any() else np.nan,
                             "mean_gate_theta": g["gate_theta"].mean(), "mean_true_outer_auroc": g["gamma_true_outer"].mean()})
    return pd.DataFrame(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    a = ap.parse_args(argv)
    df = pd.read_csv(a.csv)
    base = os.path.splitext(a.csv)[0]
    pd.set_option("display.width", 200, "display.max_columns", 30, "display.float_format", lambda v: f"{v:.3f}")
    for name, tab in (("coverage", coverage_table(df)), ("holm", holm_table(df)), ("gate", gate_table(df))):
        tab.to_csv(f"{base}_{name}_summary.csv", index=False)
        print(f"\n=== {name} ===")
        print(tab.head(40).to_string(index=False))
    print("\nreplicates:", len(df), "| scenarios:", df["sc_name"].nunique())


if __name__ == "__main__":
    main()
