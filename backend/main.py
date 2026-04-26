"""
main.py
UNMAPPED — FastAPI backend
3 routes:
  POST /profile   — Module 1: Skills Signal Engine
  POST /risk      — Module 2: AI Readiness & Displacement Risk
  GET  /config/{country} — Country config switcher
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from skills_mapper import build_profile
from risk_engine import get_risk_assessment
from config_loader import load_country_config, list_available_countries

app = FastAPI(
    title="UNMAPPED API",
    description="Closing the distance between real skills and economic opportunity.",
    version="1.0.0"
)

# Allow frontend (HTML file) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request Models ──────────────────────────────────────────────────────────

class ProfileRequest(BaseModel):
    name: str
    age: Optional[str] = ""
    education: str              # none / primary / secondary / vocational / tertiary
    experience: str             # free text — what they've done
    skills: str                 # free text — what they can do
    languages: Optional[List[str]] = []
    country: Optional[str] = "ghana"


class RiskRequest(BaseModel):
    profile: dict
    country: Optional[str] = "ghana"


# ── Routes ──────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "message": "UNMAPPED API is running.",
        "endpoints": ["/profile", "/risk", "/config/{country}", "/countries"]
    }


@app.post("/profile")
def generate_profile(req: ProfileRequest):
    """
    Module 1 — Skills Signal Engine
    Takes user form input, returns a portable skills profile.
    """
    try:
        form_data = req.dict()
        country_config = load_country_config(req.country)
        profile = build_profile(form_data)

        # Enrich profile with occupation title from ILO data
        import json, os
        ilo_path = os.path.join(os.path.dirname(__file__), "data", "ilo_occupations.json")
        with open(ilo_path) as f:
            ilo_data = json.load(f)

        isco = profile["isco_code"]
        if isco in ilo_data:
            profile["occupation_title"] = ilo_data[isco]["title"]
            profile["occupation_sector"] = ilo_data[isco]["sector"]
            profile["esco_skills"] = ilo_data[isco]["esco_skills"]
            profile["avg_monthly_wage_usd"] = ilo_data[isco]["avg_monthly_wage_usd"]
            profile["employment_outlook"] = ilo_data[isco]["employment_outlook"]

        profile["country_context"] = {
            "country": country_config["country"],
            "region": country_config["region"],
            "wage_floor": country_config["wage_floor_label"],
            "youth_unemployment_pct": country_config["youth_unemployment_pct"],
        }

        return {"success": True, "profile": profile}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/risk")
def assess_risk(req: RiskRequest):
    """
    Module 2 — AI Readiness & Displacement Risk Lens
    Takes a skills profile, returns calibrated automation risk + recommendations.
    """
    try:
        country_config = load_country_config(req.country)
        assessment = get_risk_assessment(req.profile, country_config)
        return {"success": True, "assessment": assessment}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/config/{country}")
def get_country_config(country: str):
    """
    Returns country-specific configuration.
    This is the country-switching endpoint — swap config without touching code.
    """
    try:
        config = load_country_config(country)
        return {"success": True, "config": config}
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Country config not found: {country}")


@app.get("/countries")
def get_countries():
    """List all available country configurations."""
    return {"countries": list_available_countries()}