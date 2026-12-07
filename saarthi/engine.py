"""Runs the rule engine for every scheme against a citizen profile, and
builds the "why not eligible" counterfactual: the minimal set of failing
conditions that would need to change, computed structurally from the trace
-- not phrased by guessing, but derived from the actual rule tree.
"""
from dataclasses import dataclass

from .rules import TraceNode, evaluate_trace, trace_to_dict
from .schemes import SCHEMES

FIELD_LABELS = {
    "age": ("age", "வயது", "years", "ஆண்டுகள்"),
    "annual_income": ("annual income", "ஆண்டு வருமானம்", "", ""),
    "land_holding_acres": ("land holding", "நில உடைமை", "acres", "ஏக்கர்"),
    "is_bpl": ("BPL card status", "பிபிஎல் கார்டு நிலை", "", ""),
    "is_widow": ("widow status", "விதவை நிலை", "", ""),
    "has_disability": ("disability status", "மாற்றுத்திறனாளி நிலை", "", ""),
    "is_student": ("student status", "மாணவர் நிலை", "", ""),
    "is_income_tax_payee": ("income-tax payer status", "வருமான வரி செலுத்துநர் நிலை", "", ""),
    "is_government_employee": ("government employee status", "அரசு ஊழியர் நிலை", "", ""),
    "applying_for_marriage_assistance": ("marriage assistance application", "திருமண உதவி விண்ணப்பம்", "", ""),
    "occupation": ("occupation", "தொழில்", "", ""),
    "gender": ("gender", "பாலினம்", "", ""),
    "caste_category": ("caste category", "சாதி பிரிவு", "", ""),
    "school_type": ("school type", "பள்ளி வகை", "", ""),
    "class_level": ("education level", "கல்வி நிலை", "", ""),
    "house_type": ("house type", "வீட்டு வகை", "", ""),
    "state": ("state", "மாநிலம்", "", ""),
}


def _fmt(field: str, value) -> str:
    if field == "annual_income":
        return f"₹{value:,.0f}"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return " / ".join(str(v) for v in value)
    return str(value)


def _fmt_num(field: str, n: float) -> str:
    return f"₹{n:,.0f}" if field == "annual_income" else f"{n:,.1f}"


def leaf_gap(node: TraceNode) -> float:
    """0 if the leaf already passes; otherwise a comparable numeric 'how
    far off' distance, used to pick the easiest branch in an 'any' group."""
    if node.passed:
        return 0.0
    if node.op in (">=", ">") and isinstance(node.actual, (int, float)) and isinstance(node.value, (int, float)):
        return max(0.0, float(node.value) - float(node.actual or 0))
    if node.op in ("<=", "<") and isinstance(node.actual, (int, float)) and isinstance(node.value, (int, float)):
        return max(0.0, float(node.actual or 0) - float(node.value))
    return 1.0  # categorical / boolean mismatch: unit distance


def describe_leaf(node: TraceNode, negate: bool = False) -> tuple:
    """English/Tamil text describing what must change for this leaf (or,
    if negate=True, this NOT-wrapped leaf) to flip from fail to pass."""
    label_en, label_ta, unit_en, unit_ta = FIELD_LABELS.get(node.field, (node.field, node.field, "", ""))
    actual_disp = _fmt(node.field, node.actual)
    value_disp = _fmt(node.field, node.value)

    if negate:
        en = f"Your {label_en} is '{actual_disp}', but this scheme requires you NOT to meet that condition."
        ta = f"உங்கள் {label_ta} '{actual_disp}' ஆக உள்ளது, ஆனால் இந்த திட்டத்திற்கு இந்த நிபந்தனையை பூர்த்தி செய்யக் கூடாது."
        return en, ta

    if node.op in (">=", ">"):
        gap = leaf_gap(node)
        gap_disp = _fmt_num(node.field, gap)
        en = f"Your {label_en} is {actual_disp} {unit_en}; you need at least {value_disp} {unit_en} (short by {gap_disp} {unit_en})."
        ta = f"உங்கள் {label_ta} {actual_disp} {unit_ta}; குறைந்தது {value_disp} {unit_ta} தேவை ({gap_disp} {unit_ta} குறைவு)."
        return en, ta
    if node.op in ("<=", "<"):
        gap = leaf_gap(node)
        gap_disp = _fmt_num(node.field, gap)
        en = f"Your {label_en} is {actual_disp} {unit_en}; the limit is {value_disp} {unit_en} (over by {gap_disp} {unit_en})."
        ta = f"உங்கள் {label_ta} {actual_disp} {unit_ta}; வரம்பு {value_disp} {unit_ta} (அதிகமாக {gap_disp} {unit_ta})."
        return en, ta
    if node.op in ("in", "not_in"):
        en = f"Your {label_en} is '{actual_disp}'; this scheme requires one of: {value_disp}."
        ta = f"உங்கள் {label_ta} '{actual_disp}' ஆக உள்ளது; இந்த திட்டத்திற்கு தேவை: {value_disp}."
        return en, ta
    en = f"Your {label_en} is '{actual_disp}'; this scheme requires '{value_disp}'."
    ta = f"உங்கள் {label_ta} '{actual_disp}' ஆக உள்ளது; இந்த திட்டத்திற்கு '{value_disp}' தேவை."
    return en, ta


def collect_fixes(node: TraceNode) -> list:
    """Walks a failed trace and returns the list of (en, ta) descriptions
    of what must change. For 'all', every failing child must be fixed. For
    'any', only the single closest-to-passing branch needs to change. For
    'not', the wrapped leaf currently holds and must stop holding."""
    if node.passed:
        return []
    if node.kind == "leaf":
        return [describe_leaf(node)]
    if node.kind == "not":
        inner = node.children[0]
        if inner.kind == "leaf":
            return [describe_leaf(inner, negate=True)]
        return collect_fixes(inner)  # best effort for a negated composite
    if node.kind == "all":
        fixes = []
        for child in node.children:
            if not child.passed:
                fixes.extend(collect_fixes(child))
        return fixes
    if node.kind == "any":
        # every child failed (since 'any' itself failed); pick the closest one
        leaves = [(leaf_gap(c), c) for c in node.children]
        leaves.sort(key=lambda t: t[0])
        return collect_fixes(leaves[0][1])
    return []


@dataclass
class SchemeResult:
    key: str
    name_en: str
    name_ta: str
    level: str
    eligible: bool
    benefit_en: str
    benefit_ta: str
    documents_en: list
    documents_ta: list
    trace: dict
    counterfactual_en: list
    counterfactual_ta: list


def evaluate_all(profile: dict) -> list:
    results = []
    for scheme in SCHEMES:
        trace = evaluate_trace(scheme.rule, profile)
        fixes = [] if trace.passed else collect_fixes(trace)
        results.append(SchemeResult(
            key=scheme.key, name_en=scheme.name_en, name_ta=scheme.name_ta, level=scheme.level,
            eligible=trace.passed, benefit_en=scheme.benefit_en, benefit_ta=scheme.benefit_ta,
            documents_en=scheme.documents_en, documents_ta=scheme.documents_ta,
            trace=trace_to_dict(trace),
            counterfactual_en=[f[0] for f in fixes], counterfactual_ta=[f[1] for f in fixes],
        ))
    return results
