"""A tiny, data-driven rule DSL (JSON-logic style) and its trace evaluator.

A rule is one of:
  {"all": [rule, ...]}
  {"any": [rule, ...]}
  {"not": rule}
  {"field": name, "op": op, "value": val}   -- a leaf condition

This is the actual eligibility engine -- not an LLM guessing, and not
scattered if/else in Python. Every decision traces back to a leaf
condition and the citizen's actual value for it, which is what makes the
"why" in "checks eligibility ... and explains why" a real, inspectable
artifact rather than a generated-sounding paragraph.
"""
from dataclasses import dataclass, field as dc_field

OPS = {
    "==": lambda a, v: a == v,
    "!=": lambda a, v: a != v,
    ">=": lambda a, v: a is not None and a >= v,
    "<=": lambda a, v: a is not None and a <= v,
    ">": lambda a, v: a is not None and a > v,
    "<": lambda a, v: a is not None and a < v,
    "in": lambda a, v: a in v,
    "not_in": lambda a, v: a not in v,
}


@dataclass
class TraceNode:
    kind: str  # "all" | "any" | "not" | "leaf"
    passed: bool
    field: str = None
    op: str = None
    value: object = None
    actual: object = None
    children: list = dc_field(default_factory=list)


def evaluate(rule: dict, profile: dict) -> bool:
    return _evaluate_trace(rule, profile).passed


def _evaluate_trace(rule: dict, profile: dict) -> TraceNode:
    if "all" in rule:
        children = [_evaluate_trace(r, profile) for r in rule["all"]]
        return TraceNode(kind="all", passed=all(c.passed for c in children), children=children)
    if "any" in rule:
        children = [_evaluate_trace(r, profile) for r in rule["any"]]
        return TraceNode(kind="any", passed=any(c.passed for c in children), children=children)
    if "not" in rule:
        child = _evaluate_trace(rule["not"], profile)
        return TraceNode(kind="not", passed=not child.passed, children=[child])

    fname, op, value = rule["field"], rule["op"], rule["value"]
    actual = profile.get(fname)
    passed = bool(OPS[op](actual, value))
    return TraceNode(kind="leaf", passed=passed, field=fname, op=op, value=value, actual=actual)


def evaluate_trace(rule: dict, profile: dict) -> TraceNode:
    return _evaluate_trace(rule, profile)


def trace_to_dict(node: TraceNode) -> dict:
    d = {"kind": node.kind, "passed": node.passed}
    if node.kind == "leaf":
        d.update({"field": node.field, "op": node.op, "value": node.value, "actual": node.actual})
    if node.children:
        d["children"] = [trace_to_dict(c) for c in node.children]
    return d
