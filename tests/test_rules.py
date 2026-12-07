from saarthi.rules import evaluate, evaluate_trace, trace_to_dict


def test_leaf_numeric_ops():
    assert evaluate({"field": "age", "op": ">=", "value": 18}, {"age": 20}) is True
    assert evaluate({"field": "age", "op": ">=", "value": 18}, {"age": 15}) is False
    assert evaluate({"field": "income", "op": "<=", "value": 100}, {"income": 100}) is True
    assert evaluate({"field": "income", "op": "<=", "value": 100}, {"income": 101}) is False


def test_leaf_in_and_equality():
    assert evaluate({"field": "state", "op": "==", "value": "TN"}, {"state": "TN"}) is True
    assert evaluate({"field": "cat", "op": "in", "value": ["a", "b"]}, {"cat": "b"}) is True
    assert evaluate({"field": "cat", "op": "in", "value": ["a", "b"]}, {"cat": "c"}) is False


def test_all_requires_every_child():
    rule = {"all": [{"field": "a", "op": "==", "value": 1}, {"field": "b", "op": "==", "value": 2}]}
    assert evaluate(rule, {"a": 1, "b": 2}) is True
    assert evaluate(rule, {"a": 1, "b": 3}) is False


def test_any_requires_one_child():
    rule = {"any": [{"field": "a", "op": "==", "value": 1}, {"field": "b", "op": "==", "value": 2}]}
    assert evaluate(rule, {"a": 9, "b": 2}) is True
    assert evaluate(rule, {"a": 9, "b": 9}) is False


def test_not_inverts():
    rule = {"not": {"field": "a", "op": "==", "value": True}}
    assert evaluate(rule, {"a": True}) is False
    assert evaluate(rule, {"a": False}) is True


def test_missing_field_is_falsy_not_crashing():
    assert evaluate({"field": "missing", "op": ">=", "value": 1}, {}) is False


def test_trace_matches_evaluate_on_random_nested_rule():
    rule = {"all": [
        {"any": [{"field": "a", "op": ">=", "value": 5}, {"field": "b", "op": "==", "value": "x"}]},
        {"not": {"field": "c", "op": "==", "value": True}},
    ]}
    profiles = [{"a": 10, "b": "y", "c": False}, {"a": 1, "b": "x", "c": True}, {"a": 1, "b": "y", "c": False}]
    for p in profiles:
        assert evaluate(rule, p) == evaluate_trace(rule, p).passed


def test_trace_to_dict_roundtrips_structure():
    rule = {"all": [{"field": "a", "op": "==", "value": 1}]}
    trace = evaluate_trace(rule, {"a": 2})
    d = trace_to_dict(trace)
    assert d["kind"] == "all"
    assert d["passed"] is False
    assert d["children"][0]["field"] == "a"
    assert d["children"][0]["actual"] == 2
