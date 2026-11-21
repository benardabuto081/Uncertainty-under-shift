import numpy as np
import pytest

from implementation.simulation.datagen import Scenario, make_dataset
from implementation.simulation.design import build_design
from implementation.simulation.gate import (GateRecords, build_gate_records, gate_bounds, gate_statistic,
                                            make_gate_stat)
from implementation.simulation.learner import LearnerConfig
from implementation.simulation.pipeline import run_outer
from implementation.simulation.truth import compute_truth

FAST = LearnerConfig(max_epochs=30, patience=5)


def _toy_gate():
    # outer fold 0: one inner fold with AUROC 0.75; outer fold 1: one inner fold with AUROC 1.0
    return GateRecords(
        K=2,
        gk=np.array([0, 0, 0, 0, 1, 1, 1, 1]),
        gj=np.array([0, 0, 0, 0, 0, 0, 0, 0]),
        gi=np.arange(8),
        gsite=np.array([0, 0, 1, 1, 2, 2, 3, 3]),
        gy=np.array([1, 0, 1, 0, 1, 0, 1, 0]),
        gp=np.array([0.9, 0.2, 0.6, 0.7, 0.9, 0.1, 0.8, 0.2]),
        omega=np.array([0.25, 0.75]), n_participants=8)


def test_gate_statistic_hand_computed():
    gamma, fold_auc = gate_statistic(_toy_gate())
    assert fold_auc[0] == pytest.approx(0.75) and fold_auc[1] == pytest.approx(1.0)
    assert gamma == pytest.approx(0.25 * 0.75 + 0.75 * 1.0)      # 0.9375


def test_gate_statistic_with_multiplicity_matches_replicated_rows():
    gr = _toy_gate()
    stat = make_gate_stat(gr)
    assert stat(np.arange(8)) == pytest.approx(0.9375)
    assert 0.5 <= stat(np.array([0, 1, 2, 3, 3, 2, 4, 5, 6, 7])) <= 1.0


def _small_setup(seed, **kw):
    sc = Scenario(n_sites=14, n_total=500, **kw)
    rng = np.random.default_rng(seed)
    x, y, site, params = make_dataset(rng, sc)
    design = build_design(rng, site, y, 4, 5, 0.2)
    return sc, x, y, site, params, design, rng


def test_gate_records_use_only_development_participants_and_site_disjoint_inner_folds():
    sc, x, y, site, params, design, rng = _small_setup(3)
    gr = build_gate_records(x, y, site, design, K_in=3, M_g=1, master_seed=5, cfg=FAST)
    for k, f in enumerate(design.folds):
        rows = gr.gk == k
        dev = set(f["train"]) | set(f["val"])
        assert set(gr.gi[rows]) == dev                               # exactly the development pool, each once
        assert rows.sum() == len(dev)
        banned = set(f["held_out"]) | set(f["held_in"])
        assert dev.isdisjoint(banned)
        site_to_inner = {}
        for s_, j_ in zip(gr.gsite[rows], gr.gj[rows]):
            assert site_to_inner.setdefault(s_, j_) == j_            # each site sits in exactly one inner fold
    assert gr.omega.sum() == pytest.approx(1.0)


def test_gate_bounds_ordering_and_determinism():
    sc, x, y, site, params, design, rng = _small_setup(4)
    gr = build_gate_records(x, y, site, design, K_in=3, M_g=1, master_seed=6, cfg=FAST)
    a = gate_bounds(gr, site, B=200, rng=np.random.default_rng(1))
    b = gate_bounds(gr, site, B=200, rng=np.random.default_rng(1))
    assert a["L_P1"] == b["L_P1"] and a["L_P2"] == b["L_P2"] and a["L_P3"] == b["L_P3"]
    for key in ("L_P1", "L_P2", "L_P3"):
        assert a[key] < a["theta"]
    assert a["S_eval"] == int(np.unique(site).size)


def test_truth_null_scenario_has_small_D1_and_no_classification_gap():
    sc, x, y, site, params, design, rng = _small_setup(
        5, prev_sigma=0.0, fingerprint_sd=0.0, site_signal_sd=0.0, target_auroc=0.75)
    rec, members = run_outer(x, y, site, design, M=3, master_seed=7, cfg=FAST, return_members=True)
    tr = compute_truth(sc, params, design, members, rec, np.random.default_rng(11), m_truth=6, n_new_sites=30)
    assert abs(tr["class_auroc_in"] - tr["class_auroc_out"]) < 0.05
    assert abs(tr["D1"]) < 0.08


def test_truth_shortcut_scenario_creates_a_held_out_classification_gap():
    sc, x, y, site, params, design, rng = _small_setup(
        6, prev_sigma=1.5, fingerprint_sd=2.0, site_signal_sd=0.3, target_auroc=0.65, size_sigma=0.4)
    rec, members = run_outer(x, y, site, design, M=3, master_seed=8, cfg=FAST, return_members=True)
    tr = compute_truth(sc, params, design, members, rec, np.random.default_rng(12), m_truth=6, n_new_sites=30)
    assert tr["class_auroc_in"] - tr["class_auroc_out"] > 0.03
    assert np.isfinite(tr["gamma_true_outer"]) and 0.3 < tr["gamma_true_outer"] < 1.0
