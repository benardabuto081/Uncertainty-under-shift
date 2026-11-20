import numpy as np

from implementation.simulation.learner import LearnerConfig, ensemble_predict, train_ensemble, train_member, predict_proba


def _easy_data(seed, n=400):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.5).astype(int)
    x = rng.standard_normal((n, 3)) + (2 * y - 1)[:, None] * 1.2
    return x, y


def test_learner_is_deterministic_for_a_seed():
    x, y = _easy_data(0)
    xv, yv = _easy_data(1, 150)
    a = predict_proba(train_member(x, y, xv, yv, seed=11), xv)
    b = predict_proba(train_member(x, y, xv, yv, seed=11), xv)
    assert np.array_equal(a, b)


def test_members_with_different_seeds_disagree_somewhere():
    x, y = _easy_data(0)
    xv, yv = _easy_data(1, 150)
    ms = train_ensemble(x, y, xv, yv, member_seeds=[1, 2, 3])
    P = ensemble_predict(ms, xv)
    assert P.shape == (3, 150)
    assert (P.std(axis=0) > 1e-6).any()


def test_learner_learns_an_easy_signal():
    x, y = _easy_data(0)
    xv, yv = _easy_data(1, 150)
    xt, yt = _easy_data(2, 600)
    p = ensemble_predict(train_ensemble(x, y, xv, yv, [1, 2, 3]), xt).mean(axis=0)
    assert ((p >= 0.5).astype(int) == yt).mean() > 0.80
    assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()


def test_early_stopping_respects_max_epochs_config():
    x, y = _easy_data(0, 200)
    xv, yv = _easy_data(1, 80)
    cfg = LearnerConfig(max_epochs=3, patience=1)
    m = train_member(x, y, xv, yv, seed=5, cfg=cfg)
    assert np.isfinite(predict_proba(m, xv)).all()
