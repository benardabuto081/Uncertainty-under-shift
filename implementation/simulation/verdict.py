"""Compact verdicts on simulation output against the pre-specified criteria (specification section 8 and DR-024).

Screening logic: a cell (scenario, estimand, procedure) is 'clearly below' the coverage threshold when coverage + 2 * Monte Carlo SE < threshold.
The strict section 8 criteria are applied at the 1000-replicate pass; this module also reports the strict point-estimate checks.
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

ALL_PROCS = ("P1", "P1b", "P2", "P2b", "P3")
EST = ("D1", "D2", "D3")
ENDPOINTS = ("G_c50", "G_c70", "G_c80", "G_c90", "G_aurc")
COVERAGE_THRESHOLD = 0.93
FWER_THRESHOLD = 0.06


def _procs(df):
    return tuple(p for p in ALL_PROCS if f"{p}_D1_cover" in df.columns)


def _level(name):
    return name.rsplit("_", 1)[-1]


def _mcse(p, n):
    return np.sqrt(np.clip(p * (1 - p), 0, None) / n) if n > 0 else np.nan


def cell_coverage(df):
    rows = []
    for (name, S), g in df.groupby(["sc_name", "sc_n_sites"]):
        for p in _procs(df):
            for k in EST:
                cov = g[f"{p}_{k}_cover"].dropna()
                if cov.size:
                    rows.append({"scenario": name, "S": int(S), "procedure": p, "estimand": k, "n": int(cov.size),
                                 "coverage": cov.mean(), "mcse": _mcse(cov.mean(), cov.size)})
    return pd.DataFrame(rows)


def screening_table(cells, thr=COVERAGE_THRESHOLD):
    rows = []
    for (p, k), g in cells.groupby(["procedure", "estimand"]):
        clearly = int(((g.coverage + 2 * g.mcse) < thr).sum())
        rows.append({"procedure": p, "estimand": k, "cells": len(g), "min_coverage": g.coverage.min(),
                     "cells_below_point": int((g.coverage < thr).sum()), "cells_clearly_below": clearly,
                     "screen": "ELIMINATE" if clearly >= 2 else ("watch" if clearly == 1 else "carry on")})
    return pd.DataFrame(rows)


def coverage_by_sites(df):
    rows = []
    for S, g in df.groupby("sc_n_sites"):
        for p in _procs(df):
            for k in EST:
                cov = g[f"{p}_{k}_cover"].dropna()
                width = (g[f"{p}_{k}_hi"] - g[f"{p}_{k}_lo"]).dropna()
                rows.append({"S": int(S), "procedure": p, "estimand": k, "n": int(cov.size),
                             "coverage": cov.mean() if cov.size else np.nan, "mcse": _mcse(cov.mean(), cov.size) if cov.size else np.nan,
                             "median_width": width.median() if width.size else np.nan})
    return pd.DataFrame(rows)


def family_error_null(df, alpha=0.05):
    """Probability that at least one of D1 to D3 is rejected by Holm in the null scenarios (family-wise error rate)."""
    nulls = df[df.sc_name.str.endswith("_null")]
    rows = []
    for p in _procs(df):
        adj = np.column_stack([nulls[f"{p}_{k}_holm"].to_numpy(dtype=float) for k in EST])
        any_rej = np.nanmax(np.where(np.isnan(adj), 1.0, adj) <= alpha, axis=1) if len(nulls) else np.array([])
        per_sc = pd.Series(any_rej, index=nulls.index).groupby(nulls.sc_name).mean() if len(nulls) else pd.Series(dtype=float)
        rows.append({"procedure": p, "null_replicates": int(len(nulls)),
                     "fwer_pooled": float(np.mean(any_rej)) if len(nulls) else np.nan,
                     "fwer_max_scenario": float(per_sc.max()) if len(per_sc) else np.nan,
                     "meets_0.06": bool(len(nulls) and np.mean(any_rej) <= FWER_THRESHOLD)})
    return pd.DataFrame(rows)


def power_by_level(df, alpha=0.05):
    rows = []
    df = df.copy()
    df["level"] = df.sc_name.map(_level)
    for lvl, g in df.groupby("level"):
        for p in _procs(df):
            for k in EST:
                adj = g[f"{p}_{k}_holm"].dropna()
                rows.append({"level": lvl, "procedure": p, "estimand": k, "reject_rate": float((adj <= alpha).mean()) if adj.size else np.nan,
                             "mean_truth": g[f"truth_{k}"].mean()})
    return pd.DataFrame(rows)


def gate_by_level(df, deltas=(0.0, 0.05, 0.10)):
    rows = []
    df = df.copy()
    df["level"] = df.sc_name.map(_level)
    for lvl, g in df.groupby("level"):
        for p in _procs(df):
            lb = g[f"gate_L_{p}"].dropna()
            row = {"level": lvl, "procedure": p, "gate_stat": g.gate_theta.mean(), "true_outer_auroc": g.gamma_true_outer.mean()}
            for d in deltas:
                row[f"pass@{d:.2f}"] = float((lb > 0.5 + d).mean()) if lb.size else np.nan
            rows.append(row)
    return pd.DataFrame(rows)


def endpoint_verdict(ep, thr=COVERAGE_THRESHOLD):
    """DR-024 rule: among endpoints with adequate coverage in strong and extreme scenarios, prefer the smallest width relative to the true effect."""
    ep = ep.copy()
    ep["level"] = ep.sc_name.map(_level)
    sub = ep[ep.level.isin(["strong", "extreme"])]
    rows = []
    for e in ENDPOINTS:
        per = []
        for name, g in sub.groupby("sc_name"):
            cov = g[f"{e}_cover"].dropna()
            width = (g[f"{e}_hi"] - g[f"{e}_lo"]).dropna()
            truth = g[f"truth_{e}"].mean()
            lo, hi = g[f"{e}_lo"], g[f"{e}_hi"]
            per.append({"cov": cov.mean() if cov.size else np.nan, "mcse": _mcse(cov.mean(), cov.size) if cov.size else np.nan,
                        "ratio": (width.median() / abs(truth)) if width.size and abs(truth) > 1e-9 else np.nan,
                        "width": width.median() if width.size else np.nan,
                        "detect": float((lo > 0).mean()) if truth > 0 else float((hi < 0).mean()), "truth": truth})
        p = pd.DataFrame(per)
        clearly = int(((p["cov"] + 2 * p["mcse"]) < thr).sum()) if len(p) else 0
        rows.append({"endpoint": e, "scenarios": len(p), "min_coverage": p["cov"].min(), "cells_clearly_below": clearly,
                     "median_width": p.width.median(), "mean_truth": p.truth.mean(), "median_width_over_truth": p.ratio.median(),
                     "sign_detect_rate": p.detect.mean(), "screen": "ELIMINATE" if clearly >= 2 else ("watch" if clearly == 1 else "carry on")})
    return pd.DataFrame(rows)


def report(core_path, endpoints_path=None):
    pd.set_option("display.width", 220, "display.max_columns", 40, "display.float_format", lambda v: f"{v:.3f}")
    lines = []
    df = pd.read_csv(core_path)
    procs = list(_procs(df))
    lines.append(f"CORE RUN: {len(df)} replicates, {df.sc_name.nunique()} scenarios, procedures {', '.join(procs)}")
    lines.append("\n[1] SCREENING against coverage >= 0.93 (cell = scenario x estimand; 'clearly below' = coverage + 2*MCSE < 0.93)")
    lines.append(screening_table(cell_coverage(df)).to_string(index=False))
    cs = coverage_by_sites(df)
    lines.append("\n[2a] COVERAGE BY NUMBER OF SITES (pooled over scenarios with that S; nominal 0.95)")
    lines.append(cs.pivot_table(index=["S", "estimand"], columns="procedure", values="coverage")[procs].to_string())
    lines.append("\n[2b] MEDIAN INTERVAL WIDTH BY NUMBER OF SITES")
    lines.append(cs.pivot_table(index=["S", "estimand"], columns="procedure", values="median_width")[procs].to_string())
    lines.append("\n[3] HOLM FAMILY-WISE ERROR IN NULL SCENARIOS (criterion <= 0.06)")
    lines.append(family_error_null(df).to_string(index=False))
    pw = power_by_level(df)
    lines.append("\n[4] HOLM REJECTION RATE BY SHIFT LEVEL (power where mean_truth > 0)")
    lines.append(pw.pivot_table(index=["level", "estimand", "mean_truth"], columns="procedure", values="reject_rate")[procs].to_string())
    gt = gate_by_level(df)
    lines.append("\n[5a] GATE STATISTIC VERSUS TRUE OUTER AUROC (same for all procedures)")
    lines.append(gt.drop_duplicates("level")[["level", "gate_stat", "true_outer_auroc"]].to_string(index=False))
    lines.append("\n[5b] GATE PASS RATE (lower bound > 0.5 + delta)")
    long = gt.melt(id_vars=["level", "procedure"], value_vars=[c for c in gt.columns if c.startswith("pass@")], var_name="delta", value_name="pass_rate")
    lines.append(long.pivot_table(index=["level", "delta"], columns="procedure", values="pass_rate")[procs].to_string())
    if endpoints_path and os.path.exists(endpoints_path):
        ep = pd.read_csv(endpoints_path)
        lines.append(f"\n[6] H2 ENDPOINT STUDY: {len(ep)} replicates (strong and extreme scenarios; DR-024 rule)")
        lines.append(endpoint_verdict(ep).to_string(index=False))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--core", required=True)
    ap.add_argument("--endpoints", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    text = report(a.core, a.endpoints)
    print(text)
    out = a.out or os.path.splitext(a.core)[0] + "_verdict.txt"
    with open(out, "w") as fh:
        fh.write(text + "\n")


if __name__ == "__main__":
    main()
