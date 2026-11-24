"""Replicate driver and grid runner for the Stage S-I simulation (specification sections 3, 4, 9, 10)."""
from __future__ import annotations

import csv
import json
import os
import platform
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from itertools import product

import numpy as np

from .datagen import Scenario, make_dataset
from .design import build_design
from .gate import build_gate_records, gate_bounds
from .inference import ESTIMAND_KEYS, holm_adjust
from .learner import LearnerConfig
from .pipeline import run_outer
from .procedures import all_procedures
from .truth import compute_truth

PROCS = ("P1", "P2", "P3")
PROCS_EXT = ("P1", "P1b", "P2", "P2b", "P3")


@dataclass(frozen=True)
class RunConfig:
    K: int = 5
    n_site_min: int = 5
    f_val: float = 0.2
    M: int = 5               # simulation ensemble size (not the study's M)
    K_in: int = 4
    M_g: int = 1
    B: int = 500
    c: float = 0.8
    m_truth: int = 10
    n_new_sites: int = 60
    extended: bool = False   # add site-only resampling procedures P1b, P2b
    learner: LearnerConfig = field(default_factory=LearnerConfig)


def build_grid():
    """The 72-scenario grid of specification section 3 (provisional)."""
    scenarios = []
    for S, N, sigma, target, (ps, fs) in product((10, 20, 40), (400, 800), (0.5, 1.2), (0.60, 0.70),
                                                  ((0.0, 0.0), (0.5, 1.0), (1.0, 1.5))):
        level = {(0.0, 0.0): "null", (0.5, 1.0): "moderate", (1.0, 1.5): "strong"}[(ps, fs)]
        scenarios.append(Scenario(name=f"S{S}_N{N}_sig{sigma}_auc{target}_{level}", n_sites=S, n_total=N, size_sigma=sigma,
                                  target_auroc=target, prev_sigma=ps, fingerprint_sd=fs,
                                  site_signal_sd=0.0 if level == "null" else 0.3))
    return scenarios


def run_replicate(sc: Scenario, sc_index: int, rep: int, base_seed: int, rc: RunConfig) -> dict:
    ss = np.random.SeedSequence([int(base_seed), int(sc_index), int(rep)])
    kids = ss.spawn(6)
    rng_data, rng_design, rng_boot, rng_truth = (np.random.default_rng(k) for k in kids[:4])
    pipe_seed = int(kids[4].generate_state(1)[0])
    gate_seed = int(kids[5].generate_state(1)[0])
    timing = {}
    t0 = time.perf_counter()
    x, y, site, params = make_dataset(rng_data, sc)
    design = build_design(rng_design, site, y, rc.K, rc.n_site_min, rc.f_val)
    rec, members = run_outer(x, y, site, design, rc.M, pipe_seed, rc.learner, return_members=True)
    timing["t_pipeline"] = time.perf_counter() - t0
    t0 = time.perf_counter()
    gr = build_gate_records(x, y, site, design, rc.K_in, rc.M_g, gate_seed, rc.learner, rc.f_val)
    gb = gate_bounds(gr, site, rc.B, np.random.default_rng(kids[5]), alpha=0.05, extended=rc.extended)
    timing["t_gate"] = time.perf_counter() - t0
    t0 = time.perf_counter()
    theta, intervals = all_procedures(rec, rc.B, rng_boot, rc.c, extended=rc.extended)
    timing["t_infer"] = time.perf_counter() - t0
    t0 = time.perf_counter()
    truth = compute_truth(sc, params, design, members, rec, rng_truth, rc.m_truth, rc.n_new_sites, rc.c, omega=gr.omega)
    timing["t_truth"] = time.perf_counter() - t0

    row = {"scenario_index": sc_index, "rep": rep, **{f"sc_{k}": v for k, v in asdict(sc).items()}}
    row["n_participants"] = int(y.size)
    row["frac_paired"] = float((design.a >= 0).mean())
    for k in ESTIMAND_KEYS:
        row[f"theta_{k}"] = theta[k]
        row[f"truth_{k}"] = truth[k]
    for name in ("auroc_in", "auroc_out", "G_in", "G_out", "R_all_in", "R_all_out", "pi_in", "pi_out"):
        row[f"est_{name}"] = theta[name]
        row[f"truth_{name}"] = truth[name]
    row["truth_class_auroc_in"] = truth["class_auroc_in"]
    row["truth_class_auroc_out"] = truth["class_auroc_out"]
    row["gamma_true_outer"] = truth["gamma_true_outer"]
    row["gate_theta"] = gb["theta"]
    row["gate_S_eval"] = gb["S_eval"]
    for p in (PROCS_EXT if rc.extended else PROCS):
        row[f"gate_L_{p}"] = gb[f"L_{p}"]
        pv = [intervals[k][p]["p"] for k in ESTIMAND_KEYS]
        adj = holm_adjust(pv)
        for j, k in enumerate(ESTIMAND_KEYS):
            iv = intervals[k][p]
            row[f"{p}_{k}_lo"], row[f"{p}_{k}_hi"], row[f"{p}_{k}_p"] = iv["lo"], iv["hi"], iv["p"]
            row[f"{p}_{k}_holm"] = float(adj[j])
            t = truth[k]
            row[f"{p}_{k}_cover"] = (float(iv["lo"] <= t <= iv["hi"])
                                     if np.isfinite(iv["lo"]) and np.isfinite(iv["hi"]) and np.isfinite(t) else float("nan"))
    row.update(timing)
    return row


def _worker(args):
    sc_dict, sc_index, rep, base_seed, rc = args
    return run_replicate(Scenario(**sc_dict), sc_index, rep, base_seed, rc)


def _done_keys(path):
    if not os.path.exists(path):
        return set(), None
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames
        return {(int(r["scenario_index"]), int(r["rep"])) for r in reader}, header


def run_grid(scenarios, indices, n_rep, out_csv, rc: RunConfig, base_seed=20261119, workers=1):
    """Run (scenario, replicate) tasks, appending one CSV row per replicate; completed tasks are skipped, so a run can be resumed."""
    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    done, header = _done_keys(out_csv)
    # replicate-first order: every scenario advances together, so an interrupted run has balanced replicate counts
    tasks = [(asdict(scenarios[i]), i, r, base_seed, rc) for r in range(n_rep) for i in indices if (i, r) not in done]
    if not tasks:
        return 0
    if workers > 1:
        from multiprocessing import Pool
        pool = Pool(workers)
        stream = pool.imap_unordered(_worker, tasks)
    else:
        pool = None
        stream = map(_worker, tasks)
    n = 0
    try:
        with open(out_csv, "a", newline="") as fh:
            writer = None
            for row in stream:
                if writer is None:
                    cols = header or list(row.keys())
                    writer = csv.DictWriter(fh, fieldnames=cols)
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


def write_run_config(path, rc: RunConfig, scenarios, indices, n_rep, base_seed, workers):
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        commit = "unknown"
    import numpy, scipy
    info = {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "git_commit": commit,
            "python": sys.version.split()[0], "numpy": numpy.__version__, "scipy": scipy.__version__,
            "platform": platform.platform(), "cpu_count": os.cpu_count(), "workers": workers,
            "base_seed": base_seed, "n_rep": n_rep, "run_config": asdict(rc),
            "scenarios": {int(i): asdict(scenarios[i]) for i in indices}}
    with open(path, "w") as fh:
        json.dump(info, fh, indent=2, default=str)


def core_scenarios():
    """12-scenario fractional core design for the S-I main run (specification amendment of 2026-11-19).

    Levels: null (no site structure), moderate, strong, extreme. Each level has three scenarios; each S in (10, 20, 40) appears four times.
    """
    levels = {"null": (0.0, 0.0, 0.0), "moderate": (0.5, 1.0, 0.3), "strong": (1.0, 1.5, 0.3), "extreme": (1.5, 2.0, 0.3)}
    design = [
        ("null", 10, 400, 1.2, 0.60), ("null", 20, 800, 0.5, 0.70), ("null", 40, 800, 1.2, 0.60),
        ("moderate", 10, 800, 0.5, 0.70), ("moderate", 20, 400, 1.2, 0.60), ("moderate", 40, 400, 0.5, 0.70),
        ("strong", 10, 400, 0.5, 0.70), ("strong", 20, 800, 1.2, 0.60), ("strong", 40, 800, 0.5, 0.60),
        ("extreme", 20, 400, 0.5, 0.70), ("extreme", 40, 800, 1.2, 0.70), ("extreme", 10, 800, 1.2, 0.60),
    ]
    out = []
    for level, S, N, sigma, target in design:
        ps, fs, ss = levels[level]
        out.append(Scenario(name=f"core_S{S}_N{N}_sig{sigma}_auc{target}_{level}", n_sites=S, n_total=N, size_sigma=sigma,
                            target_auroc=target, prev_sigma=ps, fingerprint_sd=fs, site_signal_sd=ss))
    return out


def power_scenarios():
    """Larger-N scenarios to find the sample size at which D1 and D2 become detectable (S = 40 sites)."""
    levels = {"null": (0.0, 0.0, 0.0), "strong": (1.0, 1.5, 0.3), "extreme": (1.5, 2.0, 0.3)}
    design = [("null", 1600), ("strong", 1600), ("extreme", 1600), ("strong", 3200), ("extreme", 3200)]
    out = []
    for level, N in design:
        ps, fs, ss = levels[level]
        out.append(Scenario(name=f"power_S40_N{N}_sig0.5_auc0.7_{level}", n_sites=40, n_total=N, size_sigma=0.5, target_auroc=0.70,
                            prev_sigma=ps, fingerprint_sd=fs, site_signal_sd=ss))
    return out


def shortcut_scenarios():
    """Shared-shortcut scenarios: a feature block whose relation to the class has a site-specific sign, learnable by every ensemble member."""
    out = []
    for S, strength in ((20, 1.5), (40, 1.5), (20, 3.0), (40, 3.0)):
        out.append(Scenario(name=f"shortcut_S{S}_N800_str{strength}_shortcut", n_sites=S, n_total=800, size_sigma=0.5, target_auroc=0.65,
                            prev_sigma=0.3, fingerprint_sd=2.0, site_signal_sd=0.3, shortcut_strength=strength, shortcut_flip_prob=0.3))
    return out
