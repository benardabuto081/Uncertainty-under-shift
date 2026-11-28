import json
import re

import numpy as np
import pandas as pd

from implementation.audit.cohort_audit import (REQUIREMENTS, _check_filled, build_cohort_table, evaluate, main,
                                               safe_lines)

TH = {"min_sites": 10, "min_site_n": 20, "min_site_dx": 5, "min_participants": 300, "K": 5, "min_group_n": 40,
      "min_group_dx": 10, "min_group_pd_fraction": 0.15, "min_imaging_fraction": 0.90, "max_missing_site": 0.05,
      "max_missing_age_sex": 0.10, "pd_fraction_range": [0.25, 0.75]}


def _write_files(tmp_path, n_sites=15, per_site=30, pd_frac=0.5, t1_frac=1.0, missing_site=0.0, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for s in range(n_sites):
        for i in range(per_site):
            rows.append((f"P{s:02d}{i:03d}", "Parkinson's Disease" if rng.random() < pd_frac else "Healthy Control", f"C{s:02d}"))
    ids = [r[0] for r in rows]
    status = pd.DataFrame({"PATNO": ids, "COHORT": [r[1] for r in rows], "SEX": "M"})
    site = pd.DataFrame({"PATNO": ids, "CNO": [r[2] if rng.random() >= missing_site else "" for r in rows]})
    has = rng.random(len(ids)) < t1_frac
    imaging = pd.DataFrame({"Subject": [i for i, h in zip(ids, has) if h], "Visit": "BL", "Description": "MPRAGE GRAPPA"})
    imaging = pd.concat([imaging, pd.DataFrame({"Subject": ids[:5], "Visit": "V04", "Description": "DTI"})])
    tmp_path.mkdir(exist_ok=True)
    status.to_csv(tmp_path / "status.csv", index=False)
    site.to_csv(tmp_path / "site.csv", index=False)
    imaging.to_csv(tmp_path / "imaging.csv", index=False)
    return {"sources": {"status": {"path": str(tmp_path / "status.csv"), "id": "PATNO", "group": "COHORT", "sex": "SEX", "age": None},
                        "site": {"path": str(tmp_path / "site.csv"), "id": "PATNO", "site": "CNO"},
                        "imaging": {"path": str(tmp_path / "imaging.csv"), "id": "Subject", "visit": "Visit", "description": "Description"}},
            "group_labels": {"PD": ["Parkinson's Disease"], "HC": ["Healthy Control"]}, "baseline_visit_values": ["BL"],
            "t1_regex": "MPRAGE|T1", "thresholds": TH}


def test_good_cohort_passes_everything(tmp_path):
    cfg = _write_files(tmp_path)
    res, prof = evaluate(build_cohort_table(cfg, "."), TH)
    assert all(v[0] for v in res.values()), {k: v for k, v in res.items() if not v[0]}
    assert safe_lines(res)[-1] == "OVERALL: GO" and len(prof) == 15


def test_too_few_sites_fails_r1(tmp_path):
    cfg = _write_files(tmp_path, n_sites=6, per_site=60)
    res, _ = evaluate(build_cohort_table(cfg, "."), TH)
    assert not res["R1"][0]


def test_groups_too_small_fail_r3(tmp_path):
    cfg = _write_files(tmp_path)                                  # 15 sites x 30 participants
    res, _ = evaluate(build_cohort_table(cfg, "."), {**TH, "min_group_n": 200})
    assert res["R1"][0] and not res["R3"][0]


def test_low_imaging_fraction_fails_r4(tmp_path):
    cfg = _write_files(tmp_path, t1_frac=0.5)
    res, _ = evaluate(build_cohort_table(cfg, "."), TH)
    assert not res["R4"][0]


def test_missing_site_ids_fail_r5(tmp_path):
    cfg = _write_files(tmp_path, missing_site=0.2)
    res, _ = evaluate(build_cohort_table(cfg, "."), TH)
    assert not res["R5"][0]


def test_imbalanced_diagnoses_fail_r6(tmp_path):
    cfg = _write_files(tmp_path, pd_frac=0.9)
    res, _ = evaluate(build_cohort_table(cfg, "."), TH)
    assert not res["R6"][0]


def test_baseline_visit_and_regex_filter_imaging_rows(tmp_path):
    cfg = _write_files(tmp_path, n_sites=2, per_site=10)
    table = build_cohort_table(cfg, ".")
    assert table.has_t1.all()                                   # the five DTI rows at another visit must not matter
    cfg["t1_regex"] = "NOMATCH"
    assert not build_cohort_table(cfg, ".").has_t1.any()


def test_default_output_contains_no_counts_and_config_placeholders_are_caught(tmp_path, capsys):
    cfg = _write_files(tmp_path)
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(cfg))
    code = main(["--config", str(p), "--private-dir", str(tmp_path / "priv")])
    out = capsys.readouterr().out
    assert code == 0
    allowed_labels = {f"{k} {v}" for k, v in REQUIREMENTS.items()}
    for line in out.strip().splitlines():
        if line.startswith("R"):
            label, verdict = line.rsplit(": ", 1)
            assert label in allowed_labels and verdict in ("PASS", "FAIL"), line
        else:
            assert re.fullmatch(r"OVERALL: GO|OVERALL: NO-GO \(failed: [R1-6, ]+\)", line), line
    assert (tmp_path / "priv" / "audit_details.json").exists() and (tmp_path / "priv" / "site_profile.csv").exists()
    assert _check_filled({"a": {"b": "FILL"}, "c": ["x", "FILL"]}) == ["a.b", "c[1]"]
    template = json.load(open("implementation/audit/audit_config.json"))
    assert _check_filled(template)
