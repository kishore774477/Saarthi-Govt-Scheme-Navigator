"""Monte Carlo coverage sweep: generate many synthetic citizen profiles
from plausible (not uniform-random-nonsense) distributions, run every
scheme's rule against each, and report real measured coverage statistics
-- not assumed or hand-picked numbers.
"""
import random

from .engine import evaluate_all
from .profile import CitizenProfile
from .schemes import SCHEMES

N_PROFILES = 2000


def _random_profile(rng: random.Random) -> CitizenProfile:
    age = rng.randint(1, 90)
    occupation = rng.choices(
        ["farmer", "laborer", "salaried", "self_employed", "unemployed", "student", "other"],
        weights=[18, 15, 20, 12, 10, 15, 10],
    )[0]
    is_student = occupation == "student" or (age <= 22 and rng.random() < 0.5)
    gender = rng.choices(["male", "female", "other"], weights=[48, 48, 4])[0]
    is_bpl = rng.random() < 0.25
    annual_income = max(0, rng.gauss(180000, 120000))
    land_holding = round(rng.choices([0, rng.uniform(0.1, 3), rng.uniform(3, 10)], weights=[55, 30, 15])[0], 2) if occupation == "farmer" else 0.0
    house_type = rng.choices(["pucca", "kutcha", "landless"], weights=[55, 30, 15])[0]
    caste_category = rng.choices(["general", "obc", "sc", "st"], weights=[30, 42, 18, 10])[0]
    school_type = rng.choices(["govt", "aided", "private", "none"], weights=[35, 15, 25, 25])[0] if is_student else "none"
    class_level = "none"
    if is_student:
        class_level = rng.choices(
            ["school", "12th_pass", "undergraduate_first_year", "undergraduate", "postgraduate"],
            weights=[40, 15, 15, 20, 10],
        )[0]
    is_widow = gender == "female" and age >= 35 and rng.random() < 0.12
    applying_for_marriage = gender == "female" and 18 <= age <= 35 and rng.random() < 0.08
    is_income_tax_payee = annual_income > 500000 and rng.random() < 0.7
    is_government_employee = occupation == "salaried" and rng.random() < 0.25

    return CitizenProfile(
        age=age, annual_income=round(annual_income, 2), occupation=occupation,
        land_holding_acres=land_holding, is_bpl=is_bpl, gender=gender, is_widow=is_widow,
        caste_category=caste_category, has_disability=rng.random() < 0.05, is_student=is_student,
        school_type=school_type, class_level=class_level, house_type=house_type,
        is_income_tax_payee=is_income_tax_payee, is_government_employee=is_government_employee,
        applying_for_marriage_assistance=applying_for_marriage, state="TN",
    )


def sweep(n_profiles: int = N_PROFILES, seed: int = 2026) -> dict:
    rng = random.Random(seed)
    per_scheme_matches = {s.key: 0 for s in SCHEMES}
    matched_counts = []
    zero_match = 0

    for _ in range(n_profiles):
        profile = _random_profile(rng)
        results = evaluate_all(profile.to_dict())
        n_matched = sum(1 for r in results if r.eligible)
        matched_counts.append(n_matched)
        if n_matched == 0:
            zero_match += 1
        for r in results:
            if r.eligible:
                per_scheme_matches[r.key] += 1

    return {
        "n_profiles": n_profiles,
        "avg_schemes_matched": round(sum(matched_counts) / n_profiles, 3),
        "pct_matching_zero_schemes": round(100 * zero_match / n_profiles, 2),
        "pct_matching_at_least_one": round(100 * (n_profiles - zero_match) / n_profiles, 2),
        "match_rate_by_scheme_pct": {k: round(100 * v / n_profiles, 2) for k, v in per_scheme_matches.items()},
    }
