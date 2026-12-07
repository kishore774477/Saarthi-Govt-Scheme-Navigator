from fastapi.testclient import TestClient
from saarthi.server import create_app


def make_client():
    return TestClient(create_app(precompute=False))


def test_meta_lists_all_schemes():
    client = make_client()
    r = client.get("/api/meta")
    assert r.status_code == 200
    assert len(r.json()["schemes"]) == 8


def test_evaluate_default_profile():
    client = make_client()
    r = client.post("/api/evaluate", json={})
    assert r.status_code == 200
    body = r.json()
    assert len(body["results"]) == 8
    assert "en" in body["advice"] and "ta" in body["advice"]


def test_evaluate_eligible_farmer():
    client = make_client()
    r = client.post("/api/evaluate", json={"occupation": "farmer", "land_holding_acres": 2.0})
    body = r.json()
    pm_kisan = next(x for x in body["results"] if x["key"] == "pm_kisan")
    assert pm_kisan["eligible"] is True
    assert pm_kisan["counterfactual_en"] == []


def test_evaluate_ineligible_has_counterfactual_and_trace():
    client = make_client()
    r = client.post("/api/evaluate", json={"occupation": "farmer", "land_holding_acres": 8.0})
    body = r.json()
    pm_kisan = next(x for x in body["results"] if x["key"] == "pm_kisan")
    assert pm_kisan["eligible"] is False
    assert len(pm_kisan["counterfactual_en"]) > 0
    assert pm_kisan["trace"]["kind"] == "all"


def test_sweep_endpoint():
    client = make_client()
    r = client.get("/api/sweep")
    assert r.status_code == 200
    body = r.json()
    assert body["n_profiles"] > 0
    assert "match_rate_by_scheme_pct" in body
