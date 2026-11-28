"""Metadata-only cohort audit with pass/fail output that is safe to share (requirements R1 to R6 of the feasibility assessment).

Reads metadata files named in a configuration, builds a participant table, evaluates requirements against thresholds fixed in advance, and prints ONLY
requirement names with PASS or FAIL plus an overall GO or NO-GO. Counts and tables are written to a private folder (not tracked by git) and are printed only
with --details, which is for the investigator's eyes and is not to be pasted into any AI tool.
"""
from __future__ import annotations

import argparse
import json
import os
import re

import numpy as np
import pandas as pd

from implementation.simulation.design import group_sites

REQUIREMENTS = {
    "R1": "evaluable sites",
    "R2": "participants in evaluable sites",
    "R3": "site-group fold design",
    "R4": "baseline 3D T1 coverage",
    "R5": "metadata completeness",
    "R6": "diagnosis balance",
}


def _check_filled(cfg):
    problems = []

    def walk(obj, path):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")
        elif isinstance(obj, str) and obj.strip().upper() == "FILL":
            problems.append(path)

    walk(cfg, "")
    return problems


def build_cohort_table(cfg, base="."):
    """Participant-level table with columns: participant_id, site_id, group (PD or HC or other), has_t1, age, sex."""
    src = cfg["sources"]
    st = pd.read_csv(os.path.join(base, src["status"]["path"]), dtype=str)
    out = pd.DataFrame({"participant_id": st[src["status"]["id"]].astype(str).str.strip(),
                        "raw_group": st[src["status"]["group"]].astype(str).str.strip()})
    for opt in ("sex", "age"):
        col = src["status"].get(opt)
        out[opt] = st[col] if col else np.nan
    labels = cfg["group_labels"]
    mapping = {str(v).strip(): g for g, vals in labels.items() for v in vals}
    out["group"] = out["raw_group"].map(mapping).fillna("other")
    out = out.drop_duplicates("participant_id")
    si = pd.read_csv(os.path.join(base, src["site"]["path"]), dtype=str)
    site = pd.DataFrame({"participant_id": si[src["site"]["id"]].astype(str).str.strip(),
                         "site_id": si[src["site"]["site"]].astype(str).str.strip().replace({"": np.nan, "nan": np.nan})})
    out = out.merge(site.drop_duplicates("participant_id"), on="participant_id", how="left")
    im = pd.read_csv(os.path.join(base, src["imaging"]["path"]), dtype=str)
    cols = src["imaging"]
    is_base = im[cols["visit"]].astype(str).str.strip().isin([str(v) for v in cfg["baseline_visit_values"]])
    is_t1 = im[cols["description"]].astype(str).str.contains(cfg["t1_regex"], flags=re.IGNORECASE, regex=True, na=False)
    ids_t1 = set(im.loc[is_base & is_t1, cols["id"]].astype(str).str.strip())
    out["has_t1"] = out["participant_id"].isin(ids_t1)
    return out[["participant_id", "site_id", "group", "has_t1", "age", "sex"]]


def _group_design(sites_df, K, th, n_seeds=50):
    """Search seeded site groupings for one meeting the per-group size and diagnosis requirements. Returns (found, best_group_stats)."""
    sizes = sites_df["n"].to_numpy()
    pds = sites_df["n_pd"].to_numpy()
    if sizes.size < K:
        return False, None
    best = None
    for seed in range(n_seeds):
        g = group_sites(np.random.default_rng(seed), sizes, pds, K)
        n_g = np.bincount(g, weights=sizes, minlength=K)
        pd_g = np.bincount(g, weights=pds, minlength=K)
        hc_g = n_g - pd_g
        ok = ((n_g >= th["min_group_n"]) & (pd_g >= th["min_group_dx"]) & (hc_g >= th["min_group_dx"])).all()
        frac = pd_g / np.maximum(n_g, 1)
        balance_ok = ((frac >= th["min_group_pd_fraction"]) & (frac <= 1 - th["min_group_pd_fraction"])).all()
        if ok and (best is None or balance_ok):
            best = {"seed": seed, "n_g": n_g, "pd_g": pd_g, "balance_ok": bool(balance_ok)}
            if balance_ok:
                return True, best
    return best is not None, best


def evaluate(table, th):
    """Return ({requirement: (passed, details)}, site_profile)."""
    elig = table[table.group.isin(["PD", "HC"])]
    res = {}
    n_elig = len(elig)
    n_missing_site = int(elig.site_id.isna().sum())
    analysis = elig[elig.has_t1 & elig.site_id.notna()]
    per_site = analysis.groupby("site_id").agg(n=("participant_id", "size"), n_pd=("group", lambda s: int((s == "PD").sum())))
    per_site["n_hc"] = per_site["n"] - per_site["n_pd"]
    evaluable = per_site[(per_site.n >= th["min_site_n"]) & (per_site.n_pd >= th["min_site_dx"]) & (per_site.n_hc >= th["min_site_dx"])]
    res["R1"] = (len(evaluable) >= th["min_sites"], {"evaluable_sites": len(evaluable), "required": th["min_sites"]})
    n_in = int(evaluable.n.sum()) if len(evaluable) else 0
    res["R2"] = (n_in >= th["min_participants"], {"participants_in_evaluable_sites": n_in, "required": th["min_participants"]})
    found, best = _group_design(evaluable, th["K"], th) if len(evaluable) else (False, None)
    res["R3"] = (found, {"K": th["K"], "found": found, "group_n": None if best is None else best["n_g"].tolist(),
                         "group_pd": None if best is None else best["pd_g"].tolist()})
    t1_frac = float(elig.has_t1.mean()) if n_elig else 0.0
    res["R4"] = (t1_frac >= th["min_imaging_fraction"], {"t1_fraction": t1_frac, "required": th["min_imaging_fraction"]})
    miss_site = n_missing_site / n_elig if n_elig else 1.0
    miss_extra = [float(elig[c].isna().mean()) for c in ("age", "sex") if elig[c].notna().any()]
    r5 = miss_site <= th["max_missing_site"] and all(m <= th["max_missing_age_sex"] for m in miss_extra)
    res["R5"] = (bool(r5), {"missing_site_fraction": miss_site, "missing_age_sex_fractions": miss_extra})
    pd_frac = float((analysis.group == "PD").mean()) if len(analysis) else 0.0
    balance_ok = bool(found and best is not None and best["balance_ok"])
    res["R6"] = (th["pd_fraction_range"][0] <= pd_frac <= th["pd_fraction_range"][1] and balance_ok,
                 {"pd_fraction": pd_frac, "group_balance_ok": balance_ok})
    site_profile = evaluable.reset_index(drop=True)
    return res, site_profile


def safe_lines(results):
    lines = [f"{k} {REQUIREMENTS[k]}: {'PASS' if results[k][0] else 'FAIL'}" for k in sorted(results)]
    failed = [k for k in sorted(results) if not results[k][0]]
    lines.append("OVERALL: GO" if not failed else "OVERALL: NO-GO (failed: " + ", ".join(failed) + ")")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="implementation/audit/audit_config.json")
    ap.add_argument("--private-dir", default="private")
    ap.add_argument("--details", action="store_true", help="print counts (investigator only; never paste into an AI tool)")
    a = ap.parse_args(argv)
    cfg = json.load(open(a.config))
    problems = _check_filled(cfg)
    if problems:
        print("CONFIGURATION INCOMPLETE: fill these entries in", a.config)
        for p in problems:
            print("  ", p)
        return 2
    table = build_cohort_table(cfg)
    results, site_profile = evaluate(table, cfg["thresholds"])
    os.makedirs(a.private_dir, exist_ok=True)
    with open(os.path.join(a.private_dir, "audit_details.json"), "w") as fh:
        json.dump({k: {"passed": bool(v[0]), "details": v[1]} for k, v in results.items()}, fh, indent=2, default=str)
    site_profile.to_csv(os.path.join(a.private_dir, "site_profile.csv"), index=False)
    for line in safe_lines(results):
        print(line)
    if a.details:
        print(json.dumps({k: v[1] for k, v in results.items()}, indent=2, default=str))
    return 0 if all(v[0] for v in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
