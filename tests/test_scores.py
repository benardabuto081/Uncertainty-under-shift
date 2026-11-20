import numpy as np
from scipy.stats import rankdata

from implementation.simulation.scores import binary_entropy, ensemble_scores, error_indicator

LN2 = np.log(2.0)


def test_T7_binary_entropy_values():
    assert np.isclose(binary_entropy(0.5), LN2)
    assert binary_entropy(0.0) == 0.0 and binary_entropy(1.0) == 0.0


def test_T7_mutual_information_is_non_negative():
    rng = np.random.default_rng(0)
    for _ in range(50):
        P = rng.random((int(rng.integers(2, 8)), 30))
        assert (ensemble_scores(P)["u_MI"] >= 0).all()


def test_T7_mutual_information_zero_for_one_member():
    P = np.random.default_rng(1).random((1, 40))
    assert np.allclose(ensemble_scores(P)["u_MI"], 0.0)


def test_T7_mutual_information_zero_when_members_identical():
    row = np.random.default_rng(2).random(40)
    P = np.vstack([row, row, row])
    assert np.allclose(ensemble_scores(P)["u_MI"], 0.0, atol=1e-12)


def test_T7_mutual_information_maximal_for_confident_disagreement():
    P = np.array([[0.0], [1.0]])
    s = ensemble_scores(P)
    assert np.isclose(s["u_MI"][0], LN2) and np.isclose(s["u_H"][0], LN2) and np.isclose(s["u_A"][0], 0.0)


def test_T7_total_uncertainty_decomposes():
    P = np.random.default_rng(3).random((5, 60))
    s = ensemble_scores(P)
    assert np.allclose(s["u_H"], s["u_MI"] + s["u_A"])


def test_T7_entropy_and_max_confidence_rank_identically():
    p_bar = np.random.default_rng(4).random(200)
    s = ensemble_scores(p_bar[None, :])
    assert np.array_equal(rankdata(s["u_H"]), rankdata(-s["conf"]))


def test_error_indicator_threshold():
    p = np.array([0.2, 0.5, 0.9])
    y = np.array([0, 0, 1])
    assert error_indicator(p, y).tolist() == [0, 1, 0]
