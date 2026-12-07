from saarthi.evaluate import sweep
from saarthi.schemes import SCHEMES


def test_sweep_is_deterministic_for_same_seed():
    a = sweep(n_profiles=200, seed=1)
    b = sweep(n_profiles=200, seed=1)
    assert a == b


def test_sweep_different_seeds_can_differ():
    a = sweep(n_profiles=200, seed=1)
    b = sweep(n_profiles=200, seed=2)
    assert a["avg_schemes_matched"] != b["avg_schemes_matched"] or a["match_rate_by_scheme_pct"] != b["match_rate_by_scheme_pct"]


def test_sweep_reports_every_scheme():
    result = sweep(n_profiles=100, seed=5)
    assert set(result["match_rate_by_scheme_pct"].keys()) == {s.key for s in SCHEMES}


def test_sweep_percentages_are_internally_consistent():
    result = sweep(n_profiles=500, seed=3)
    assert abs(result["pct_matching_zero_schemes"] + result["pct_matching_at_least_one"] - 100) < 0.01


def test_sweep_match_rates_are_plausible_fractions():
    result = sweep(n_profiles=500, seed=3)
    for rate in result["match_rate_by_scheme_pct"].values():
        assert 0 <= rate <= 100
