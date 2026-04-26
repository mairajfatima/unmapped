"""
risk_engine.py
Module 2: AI Readiness & Displacement Risk Lens
Takes a skills profile + country config and returns an honest risk assessment.
Data source: Frey & Osborne (2013) calibrated for LMIC contexts.
"""

import json
import os

BASE_DIR = os.path.dirname(__file__)

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)


def get_risk_assessment(profile: dict, country_config: dict) -> dict:
    """
    Core of Module 2.
    Returns automation risk, durable skills, adjacent opportunities,
    and resilience recommendations — all grounded in real data.
    """
    frey_data = load_json(os.path.join(BASE_DIR, "data", "frey_osborne.json"))
    ilo_data = load_json(os.path.join(BASE_DIR, "data", "ilo_occupations.json"))

    isco_code = profile.get("isco_code", "1120")

    # Get occupation data
    occ_risk = frey_data.get(isco_code, frey_data["1120"])
    occ_info = ilo_data.get(isco_code, ilo_data["1120"])

    # LMIC calibration factor:
    # Automation arrives slower in high-informality economies
    # because physical infrastructure and labour costs make machines less viable
    informality_pct = country_config.get("informal_economy_pct", 70)
    internet_pct = country_config.get("internet_penetration_pct", 40)

    # Reduce raw automation probability based on local context
    # High informality = slower automation adoption
    lmic_discount = (informality_pct / 100) * 0.25
    # Low internet = digital automation arrives later
    digital_discount = ((100 - internet_pct) / 100) * 0.10

    raw_prob = occ_risk["automation_probability"]
    calibrated_prob = max(0.05, raw_prob - lmic_discount - digital_discount)

    # Education premium: higher education = slightly lower risk
    edu_score = profile.get("education_score", 3)
    edu_discount = (edu_score - 1) * 0.02  # max 0.08 reduction
    calibrated_prob = max(0.05, calibrated_prob - edu_discount)

    # Risk label
    if calibrated_prob < 0.25:
        risk_label = "Low"
        risk_color = "green"
        risk_message = "Your occupation has low automation risk in your local context. Focus on deepening specialist skills."
    elif calibrated_prob < 0.50:
        risk_label = "Medium"
        risk_color = "amber"
        risk_message = "Some tasks in your work face automation. Building adjacent skills now will protect your position."
    elif calibrated_prob < 0.70:
        risk_label = "High"
        risk_color = "orange"
        risk_message = "Your current role faces meaningful disruption risk. Adjacent skill development is urgent."
    else:
        risk_label = "Very High"
        risk_color = "red"
        risk_message = "This occupation faces severe automation risk. Transition planning is strongly recommended."

    # Adjacent opportunities — look up neighboring ISCO codes
    adjacent_codes = occ_info.get("adjacent_occupations", [])
    adjacent_jobs = []
    for code in adjacent_codes[:3]:
        if code in ilo_data:
            adj = ilo_data[code]
            adj_risk = frey_data.get(code, {})
            adjacent_jobs.append({
                "isco_code": code,
                "title": adj["title"],
                "sector": adj["sector"],
                "wage_usd": adj["avg_monthly_wage_usd"],
                "outlook": adj["employment_outlook"],
                "automation_risk": adj_risk.get("risk_level", "Unknown")
            })

    # Resilience recommendations
    recommendations = build_recommendations(
        profile, occ_risk, country_config, calibrated_prob
    )

    # Two required econometric signals (surfaced visibly to user)
    econometric_signals = {
        "signal_1": {
            "label": "Automation Exposure Score",
            "value": f"{int(calibrated_prob * 100)}%",
            "raw_value": calibrated_prob,
            "source": "Frey & Osborne (2013), calibrated for LMIC context",
            "explanation": f"The global score for this occupation is {int(raw_prob*100)}%, adjusted to {int(calibrated_prob*100)}% for {country_config['country']} based on informality ({informality_pct}%) and digital infrastructure ({internet_pct}% internet penetration)."
        },
        "signal_2": {
            "label": "Sector Employment Outlook",
            "value": occ_info["wage_growth_trend"],
            "source": "ILO ILOSTAT / World Bank WDI",
            "explanation": occ_info["employment_outlook"]
        },
        "signal_3": {
            "label": "Local Wage Floor",
            "value": country_config["wage_floor_label"],
            "source": "ILO ILOSTAT",
            "explanation": f"Minimum wage benchmark for {country_config['country']}. Your occupation average: ~${occ_info['avg_monthly_wage_usd']}/month."
        }
    }

    return {
        "isco_code": isco_code,
        "occupation_title": occ_risk["title"],
        "automation_probability_raw": raw_prob,
        "automation_probability_calibrated": round(calibrated_prob, 3),
        "risk_level": risk_label,
        "risk_color": risk_color,
        "risk_message": risk_message,
        "lmic_calibration_note": country_config.get("automation_risk_note", ""),
        "durable_skills": occ_risk["durable_skills"],
        "at_risk_tasks": occ_risk["at_risk_tasks"],
        "adjacent_opportunities": adjacent_jobs,
        "recommendations": recommendations,
        "econometric_signals": econometric_signals,
        "wittgenstein_outlook": country_config.get("wittgenstein_projection", {}),
        "data_sources": [
            "Frey & Osborne (2013) — Automation probability by occupation",
            "ILO ILOSTAT — Employment and wage data",
            "World Bank WDI — Digital infrastructure indicators",
            "Wittgenstein Centre — Education projection 2025-2035"
        ]
    }


def build_recommendations(profile, occ_risk, country_config, risk_prob):
    recs = []

    # Based on risk level
    if risk_prob > 0.5:
        recs.append({
            "priority": "High",
            "action": "Develop non-routine skills",
            "detail": "Focus on skills that require human judgment, creativity, or physical dexterity in complex environments — these resist automation longest."
        })

    if risk_prob > 0.3:
        recs.append({
            "priority": "Medium",
            "action": "Explore adjacent lower-risk occupations",
            "detail": f"Your skills are transferable to related roles with lower automation risk. See adjacent opportunities below."
        })

    # Digital recommendation based on country context
    internet_pct = country_config.get("internet_penetration_pct", 40)
    if internet_pct > 40:
        recs.append({
            "priority": "Medium",
            "action": "Build basic digital skills",
            "detail": f"{country_config['country']} has {internet_pct}% internet penetration. Digital literacy is increasingly a baseline requirement for formal employment."
        })

    # Education-based recommendation
    edu_score = profile.get("education_score", 3)
    if edu_score < 4:
        recs.append({
            "priority": "Medium",
            "action": "Consider vocational certification",
            "detail": "A TVET or vocational certificate formalises your existing skills and makes them visible to employers and training programs."
        })

    # Growth sector recommendation
    growth_sectors = country_config.get("top_growth_sectors", [])
    if growth_sectors:
        recs.append({
            "priority": "Low",
            "action": f"Monitor growth sectors in {country_config['country']}",
            "detail": f"Growing sectors: {', '.join(growth_sectors[:3])}. Consider how your current skills transfer."
        })

    return recs