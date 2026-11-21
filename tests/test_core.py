from collections import Counter

from implementation.simulation.runner import core_scenarios


def test_core_design_is_balanced_and_unique():
    sc = core_scenarios()
    assert len(sc) == 12 and len({s.name for s in sc}) == 12
    levels = Counter(s.name.rsplit("_", 1)[1] for s in sc)
    assert levels == {"null": 3, "moderate": 3, "strong": 3, "extreme": 3}
    assert Counter(s.n_sites for s in sc) == {10: 4, 20: 4, 40: 4}
    nulls = [s for s in sc if s.name.endswith("_null")]
    assert all(s.prev_sigma == 0 and s.fingerprint_sd == 0 and s.site_signal_sd == 0 for s in nulls)
