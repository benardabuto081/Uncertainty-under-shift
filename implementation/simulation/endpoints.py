"""Endpoint study for H2 (selective-prediction contrast): alternative coverage levels and an area-based capture.

Runs on the SAME datasets, designs and fitted ensembles as the main runner (identical seed derivation) and writes a separate CSV, so the main run is unaffected.
For each endpoint it reports the estimate, the conditional truth, a P1 percentile interval, coverage and width. Selection among endpoints is judged by
precision and sign detection in synthetic data only; no real data are involved.
"""
from __future__ import annotations

import csv
import os
from dataclasses import asdict

import numpy as np

from .datagen import Scenario, make_dataset
from .design import build_design
from .inference import two_stage_resample
from .metrics import pooled_selective
from .pipeline import run_outer
from .runner import RunConfig
from .truth import compute_truth

COVERAGES = {"G_c50": 0.5, "G_c70": 0.7, "G_c80": 0.8, "G_c90": 0.9}
ENDPOINTS = tuple(COVERAGES) + ("G_aurc",)


def pooled_aurc_capture(fold_arms, rng):
    """Area-based capture G_AURC = (R_all - AURC) / (R_all - AURC_oracle); AURC is the mean selective risk over all coverage levels, pooled by fold-arm size."""
    tot_n, w_a, w_o, E_tot = 0, 0.0, 0.0, 0
    for score, err in fold_arms:
        err = np.asarray(err).astype(int)
        n = err.size
        if n == 0:
            continue
        order = np.lexsort((rng.random(n), np.asarray(score, dtype=float)))
        k = np.arange(1, n + 1)
        aurc = float((np.cumsum(err[order]) / k).mean())
        E = int(err.sum())
        orc = float((np.maximum(0, k - (n - E)) / k).mean())
        w_a += n * aurc
        w_o += n * orc
        tot_n += n
        E_tot += E
    if tot_n == 0:
        return float("nan")
    R_all = E_tot / tot_n
    denom = R_all - w_o / tot_n
    return (R_all - w_a / tot_n) / denom if denom > 1e-12 else float("nan")


def _arms(rec, idx):
    idx = np.arange(rec.y.size) if idx is None else np.asarray(idx)
    arms = {"out": [], "in": []}
    for k in range(rec.K):
        for arm, fold_arr in (("out", rec.out_fold), ("in", rec.in_fold)):
            sel = idx[fold_arr[idx] == k]
            if sel.size:
                arms[arm].append((getattr(rec, arm + "_u")[sel], getattr(rec, arm + "_err")[sel]))
    return arms


def d2_endpoints(rec, idx=None, tie_seed=0):
    """Held-in minus held-out capture for each endpoint."""
    arms = _arms(rec, idx)
    out = {}
    for name, c in COVERAGES.items():
        g_in = pooled_selective(arms["in"], c, np.random.default_rng(tie_seed))["G"]
        g_out = pooled_selective(arms["out"], c, np.random.default_rng(tie_seed))["G"]
        out[name] = g_in - g_out
    out["G_aurc"] = (pooled_aurc_capture(arms["in"], np.random.default_rng(tie_seed))
                     - pooled_aurc_capture(arms["out"], np.random.default_rng(tie_seed)))
    return out


def run_endpoint_replicate(sc: Scenario, sc_index: int, rep: int, base_seed: int, rc: RunConfig) -> dict:
    ss = np.random.SeedSequence([int(base_seed), int(sc_index), int(rep)])
    kids = ss.spawn(6)
    rng_data, rng_design, rng_boot, rng_truth = (np.random.default_rng(k) for k in kids[:4])
    pipe_seed = int(kids[4].generate_state(1)[0])
    x, y, site, params = make_dataset(rng_data, sc)
    design = build_design(rng_design, site, y, rc.K, rc.n_site_min, rc.f_val)
    rec, members = run_outer(x, y, site, design, rc.M, pipe_seed, rc.learner, return_members=True)
    _, truth_rec = compute_truth(sc, params, design, members, rec, rng_truth, rc.m_truth, rc.n_new_sites, rc.c, return_records=True)
    theta = d2_endpoints(rec)
    truth = d2_endpoints(truth_rec)
    reps = np.array([[d2_endpoints(rec, two_stage_resample(rng_boot, site))[e] for e in ENDPOINTS] for _ in range(rc.B)], dtype=float)
    row = {"scenario_index": sc_index, "rep": rep, **{f"sc_{k}": v for k, v in asdict(sc).items()}}
    for j, e in enumerate(ENDPOINTS):
        r = reps[:, j][np.isfinite(reps[:, j])]
        lo, hi = (np.quantile(r, [0.025, 0.975]) if r.size >= 20 else (np.nan, np.nan))
        row[f"theta_{e}"] = theta[e]
        row[f"truth_{e}"] = truth[e]
        row[f"{e}_lo"], row[f"{e}_hi"] = float(lo), float(hi)
        row[f"{e}_cover"] = (float(lo <= truth[e] <= hi) if np.isfinite(lo) and np.isfinite(truth[e]) else float("nan"))
    return row


def _worker(args):
    sc_dict, sc_index, rep, base_seed, rc = args
    return run_endpoint_replicate(Scenario(**sc_dict), sc_index, rep, base_seed, rc)


def run_endpoint_grid(scenarios, indices, n_rep, out_csv, rc, base_seed=20261119, workers=1):
    """Resumable runner (same layout as runner.run_grid; separate CSV)."""
    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    done, header = set(), None
    if os.path.exists(out_csv):
        with open(out_csv, newline="") as fh:
            rd = csv.DictReader(fh)
            header = rd.fieldnames
            done = {(int(r["scenario_index"]), int(r["rep"])) for r in rd}
    tasks = [(asdict(scenarios[i]), i, r, base_seed, rc) for i in indices for r in range(n_rep) if (i, r) not in done]
    if not tasks:
        return 0
    pool = None
    if workers > 1:
        from multiprocessing import Pool
        pool = Pool(workers)
        stream = pool.imap_unordered(_worker, tasks)
    else:
        stream = map(_worker, tasks)
    n = 0
    try:
        with open(out_csv, "a", newline="") as fh:
            writer = None
            for row in stream:
                if writer is None:
                    writer = csv.DictWriter(fh, fieldnames=header or list(row.keys()))
                    if header is None:
                        writer.writeheader()
                writer.writerow(row)
                fh.flush()
                n += 1
    finally:
        if pool is not None:
            pool.close()
            pool.join()
    return n


def summarise_endpoints(df, by="sc_name"):
    """Per scenario and endpoint: coverage, median width, mean truth, rate of intervals excluding zero on the correct side."""
    import pandas as pd
    rows = []
    for name, g in df.groupby(by):
        for e in ENDPOINTS:
            cov = g[f"{e}_cover"].dropna()
            width = (g[f"{e}_hi"] - g[f"{e}_lo"]).dropna()
            truth = g[f"truth_{e}"].mean()
            lo, hi = g[f"{e}_lo"], g[f"{e}_hi"]
            detect = float((lo > 0).mean()) if truth > 0 else float((hi < 0).mean())
            rows.append({by: name, "endpoint": e, "n_valid": int(cov.size), "coverage": cov.mean() if cov.size else np.nan,
                         "median_width": width.median() if width.size else np.nan, "mean_truth": truth,
                         "sign_detect_rate": detect, "width_over_abs_truth": (width.median() / abs(truth)) if abs(truth) > 1e-9 and width.size else np.nan})
    return pd.DataFrame(rows)


def main(argv=None):
    import argparse
    import pandas as pd
    from .runner import build_grid, core_scenarios
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=("grid", "core"), default="core")
    ap.add_argument("--indices", type=int, nargs="*", default=None)
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--B", type=int, default=300)
    ap.add_argument("--M", type=int, default=5)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--base-seed", type=int, default=20261119)
    ap.add_argument("--out", default="experiments/results/endpoints.csv")
    ap.add_argument("--summarise-only", action="store_true")
    a = ap.parse_args(argv)
    scen = core_scenarios() if a.set == "core" else build_grid()
    rc = RunConfig(B=a.B, M=a.M)
    if not a.summarise_only:
        indices = a.indices if a.indices is not None else list(range(len(scen)))
        n = run_endpoint_grid(scen, indices, a.reps, a.out, rc, a.base_seed, a.workers)
        print("wrote", n, "new replicate rows to", a.out)
    df = pd.read_csv(a.out)
    pd.set_option("display.width", 200, "display.max_columns", 30, "display.float_format", lambda v: f"{v:.3f}")
    tab = summarise_endpoints(df)
    tab.to_csv(os.path.splitext(a.out)[0] + "_summary.csv", index=False)
    print(tab.to_string(index=False))


if __name__ == "__main__":
    main()
