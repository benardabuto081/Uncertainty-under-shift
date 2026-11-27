"""Gate operating characteristic from existing output, without re-running: pass probability as a function of the TRUE held-out AUROC.

The stored gate lower bound L_P2 = theta - t(0.95, S - 1) * se, so the implied standard error is se = (theta - L_P2) / t(0.95, S - 1).
For another one-sided level alpha the lower bound is theta - t(1 - alpha, S - 1) * se. Pass means lower bound > 0.5 + delta.
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from scipy.stats import t as t_dist

BINS = [0.0, 0.55, 0.60, 0.65, 0.70, 1.01]
LABELS = ["<0.55", "0.55-0.60", "0.60-0.65", "0.65-0.70", ">=0.70"]


def implied_lower_bound(theta, L_P2, S_eval, alpha):
    theta = np.asarray(theta, dtype=float)
    S = np.asarray(S_eval, dtype=float)
    se = (theta - np.asarray(L_P2, dtype=float)) / t_dist.ppf(0.95, S - 1)
    return theta - t_dist.ppf(1 - alpha, S - 1) * se


def pass_curve(df, alphas=(0.05, 0.10, 0.20), deltas=(0.0, 0.05)):
    d = df.dropna(subset=["gate_theta", "gate_L_P2", "gate_S_eval", "gamma_true_outer"]).copy()
    d["bin"] = pd.cut(d["gamma_true_outer"], bins=BINS, labels=LABELS, right=False)
    rows = []
    for a in alphas:
        lb = implied_lower_bound(d["gate_theta"], d["gate_L_P2"], d["gate_S_eval"], a)
        for delta in deltas:
            passed = pd.Series(lb > 0.5 + delta, index=d.index)
            for b, g in passed.groupby(d["bin"], observed=True):
                rows.append({"alpha": a, "delta": delta, "true_outer_auroc": b, "n": int(len(g)), "pass_rate": float(g.mean())})
    return pd.DataFrame(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+")
    a = ap.parse_args(argv)
    df = pd.concat([pd.read_csv(p) for p in a.csv], ignore_index=True)
    pd.set_option("display.width", 200, "display.float_format", lambda v: f"{v:.3f}")
    tab = pass_curve(df)
    print(f"replicates: {len(df)}")
    for delta in sorted(tab.delta.unique()):
        print(f"\nPASS RATE BY TRUE HELD-OUT AUROC, delta = {delta:.2f} (rows = one-sided level alpha)")
        sub = tab[tab.delta == delta]
        cols = [l for l in LABELS if l in set(sub.true_outer_auroc.astype(str))]
        print(sub.pivot_table(index="alpha", columns="true_outer_auroc", values="pass_rate", observed=True)[cols].to_string())
        print("replicates per bin:")
        print(sub[sub.alpha == sub.alpha.min()].set_index("true_outer_auroc")["n"].to_string())


if __name__ == "__main__":
    main()
