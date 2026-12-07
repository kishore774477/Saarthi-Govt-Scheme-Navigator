from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .advisor import summarize
from .engine import evaluate_all
from .evaluate import sweep
from .profile import CitizenProfile
from .schemes import SCHEMES

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


class ProfileIn(BaseModel):
    age: int = 30
    annual_income: float = 150000.0
    occupation: str = "other"
    land_holding_acres: float = 0.0
    is_bpl: bool = False
    gender: str = "male"
    is_widow: bool = False
    caste_category: str = "general"
    has_disability: bool = False
    is_student: bool = False
    school_type: str = "none"
    class_level: str = "none"
    house_type: str = "pucca"
    is_income_tax_payee: bool = False
    is_government_employee: bool = False
    applying_for_marriage_assistance: bool = False
    state: str = "TN"


def _result_to_dict(r) -> dict:
    return {
        "key": r.key, "name_en": r.name_en, "name_ta": r.name_ta, "level": r.level,
        "eligible": r.eligible, "benefit_en": r.benefit_en, "benefit_ta": r.benefit_ta,
        "documents_en": r.documents_en, "documents_ta": r.documents_ta,
        "trace": r.trace, "counterfactual_en": r.counterfactual_en, "counterfactual_ta": r.counterfactual_ta,
    }


def create_app(precompute: bool = True) -> FastAPI:
    app = FastAPI(title="Saarthi")
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    state = {}
    if precompute:
        state["sweep"] = sweep()

    @app.get("/api/meta")
    def meta():
        return {
            "name": "Saarthi",
            "schemes": [{"key": s.key, "name_en": s.name_en, "name_ta": s.name_ta, "level": s.level,
                         "summary_en": s.summary_en, "summary_ta": s.summary_ta} for s in SCHEMES],
        }

    @app.post("/api/evaluate")
    def evaluate(profile_in: ProfileIn):
        profile = CitizenProfile(**profile_in.model_dump())
        results = evaluate_all(profile.to_dict())
        advice = summarize(results)
        return {"advice": advice, "results": [_result_to_dict(r) for r in results]}

    @app.get("/api/sweep")
    def get_sweep():
        if "sweep" not in state:
            state["sweep"] = sweep()
        return state["sweep"]

    if WEB_DIR.exists():
        app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")

        @app.get("/")
        def index():
            return RedirectResponse(url="/web/index.html")

    return app


app = create_app()
