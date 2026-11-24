"""Command-line entry point. Examples:
  python -m implementation.simulation.run --timing
  python -m implementation.simulation.run --set core --reps 100 --B 300 --workers 3 --out experiments/results/core.csv
  python -m implementation.simulation.run --indices 0 35 71 --reps 5 --B 200 --out experiments/results/pilot.csv
"""
from __future__ import annotations

import argparse
import os
import time

import numpy as np

from .runner import (RunConfig, build_grid, core_scenarios, power_scenarios, run_grid, run_replicate, shortcut_scenarios,
                     write_run_config)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--timing", action="store_true", help="time a few replicates of one scenario and extrapolate")
    ap.add_argument("--set", choices=("grid", "core", "power", "shortcut"), default="grid",
                    help="72-scenario grid, the 12-scenario core design, the 5-scenario larger-N power set, or the 4-scenario shared-shortcut set")
    ap.add_argument("--indices", type=int, nargs="*", default=None, help="scenario indices within the chosen set")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--B", type=int, default=500)
    ap.add_argument("--M", type=int, default=5)
    ap.add_argument("--extended", action="store_true", help="also compute site-only resampling procedures P1b and P2b")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--base-seed", type=int, default=20261119)
    ap.add_argument("--out", default="experiments/results/pilot.csv")
    a = ap.parse_args(argv)
    grid = {"core": core_scenarios, "power": power_scenarios, "shortcut": shortcut_scenarios, "grid": build_grid}[a.set]()
    rc = RunConfig(B=a.B, M=a.M, extended=a.extended)
    if a.timing:
        idx = 35 if a.set == "grid" else 6
        print("scenario", idx, grid[idx].name)
        rows = []
        for r in range(3):
            t0 = time.perf_counter()
            rows.append(run_replicate(grid[idx], idx, r, a.base_seed, rc))
            print("replicate", r, "total %.1f s" % (time.perf_counter() - t0))
        for key in ("t_pipeline", "t_gate", "t_infer", "t_truth"):
            print("%-11s mean %.2f s" % (key, np.mean([row[key] for row in rows])))
        per_rep = float(np.mean([sum(row[k] for k in ("t_pipeline", "t_gate", "t_infer", "t_truth")) for row in rows]))
        print("mean seconds per replicate: %.1f" % per_rep)
        for reps in (100, 200):
            hours = len(grid) * reps * per_rep / 3600
            print("%d scenarios, %d replicates each, 1 worker: %.1f h; with 3 workers about %.1f h" % (len(grid), reps, hours, hours / 3))
        return
    indices = a.indices if a.indices is not None else list(range(len(grid)))
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    write_run_config(os.path.splitext(a.out)[0] + "_config.json", rc, grid, indices, a.reps, a.base_seed, a.workers)
    n = run_grid(grid, indices, a.reps, a.out, rc, a.base_seed, a.workers)
    print("wrote", n, "new replicate rows to", a.out)


if __name__ == "__main__":
    main()
