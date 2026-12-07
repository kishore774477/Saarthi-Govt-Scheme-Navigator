from saarthi.engine import evaluate_all, leaf_gap
from saarthi.profile import CitizenProfile
from saarthi.rules import evaluate
from saarthi.schemes import SCHEMES, SCHEMES_BY_KEY


def test_every_scheme_result_matches_direct_rule_evaluation():
    # Regression guard: evaluate_all's eligible flag must always agree with
    # evaluating the scheme's own rule directly -- the trace path and the
    # direct path must never silently diverge.
    profile = CitizenProfile(age=65, is_bpl=True, occupation="farmer", land_holding_acres=2.0, annual_income=90000)
    results = evaluate_all(profile.to_dict())
    for r in results:
        scheme = SCHEMES_BY_KEY[r.key]
        assert r.eligible == evaluate(scheme.rule, profile.to_dict())


def test_small_farmer_is_pm_kisan_eligible():
    profile = CitizenProfile(occupation="farmer", land_holding_acres=2.0)
    results = {r.key: r for r in evaluate_all(profile.to_dict())}
    assert results["pm_kisan"].eligible is True


def test_large_landholding_farmer_is_not_eligible_with_counterfactual():
    profile = CitizenProfile(occupation="farmer", land_holding_acres=8.0)
    results = {r.key: r for r in evaluate_all(profile.to_dict())}
    r = results["pm_kisan"]
    assert r.eligible is False
    assert any("land holding" in line for line in r.counterfactual_en)


def test_any_group_counterfactual_picks_closest_branch_only():
    # Widow, not BPL: the 'any(is_bpl, is_widow)' branch already passes via
    # is_widow, so the counterfactual must NOT ask to get a BPL card too.
    profile = CitizenProfile(gender="female", is_widow=True, is_bpl=False, applying_for_marriage_assistance=False)
    results = {r.key: r for r in evaluate_all(profile.to_dict())}
    r = results["marriage_assistance"]
    assert r.eligible is False
    assert not any("BPL" in line for line in r.counterfactual_en)
    assert any("marriage assistance application" in line for line in r.counterfactual_en)


def test_negated_leaf_counterfactual_is_readable():
    profile = CitizenProfile(age=25, is_income_tax_payee=True)
    results = {r.key: r for r in evaluate_all(profile.to_dict())}
    r = results["atal_pension"]
    assert r.eligible is False
    assert any("NOT" in line for line in r.counterfactual_en)


def test_eligible_scheme_has_no_counterfactual():
    profile = CitizenProfile(age=25, is_income_tax_payee=False)
    results = {r.key: r for r in evaluate_all(profile.to_dict())}
    r = results["atal_pension"]
    assert r.eligible is True
    assert r.counterfactual_en == []


def test_leaf_gap_zero_when_passed():
    from saarthi.rules import evaluate_trace
    node = evaluate_trace({"field": "age", "op": ">=", "value": 18}, {"age": 30})
    assert leaf_gap(node) == 0.0


def test_all_schemes_present_in_results():
    profile = CitizenProfile()
    results = evaluate_all(profile.to_dict())
    assert {r.key for r in results} == {s.key for s in SCHEMES}
