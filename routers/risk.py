from fastapi import APIRouter, HTTPException
from db.client import supabase
from models.schemas import (
    RotterdamRiskRequest,
    RotterdamRiskResponse,
    UserProfileRequest,
    SymptomLogRequest,
)
from services.risk_engine import compute_rotterdam_score
from services.anovulation_engine import assess_anovulation

router = APIRouter()


def get_latest(table: str, session_id: str):
    result = (
        supabase.table(table)
        .select("*")
        .eq("session_id", session_id)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


@router.post("/compute", response_model=RotterdamRiskResponse)
def compute_rotterdam_risk(body: RotterdamRiskRequest):
    # Get the latest data for assessment
    profile = get_latest("user_profiles", body.session_id)
    period_logs_response = (
        supabase.table("period_logs")
        .select("*")
        .eq("session_id", body.session_id)
        .execute()
    )
    period_logs = period_logs_response.data if period_logs_response.data else []
    symptoms = get_latest("symptom_logs", body.session_id)
    scan = get_latest("scan_results", body.session_id)

    # Assess anovulation
    anovulation_result = assess_anovulation(profile, period_logs, symptoms)

    # Prepare hyperandrogenism result from scan
    hyperandrogenism_result = {
        "hirsutism_score": scan.get("hirsutism_score", 0.0) if scan else 0.0,
        "acne_score": scan.get("acne_score", 0.0) if scan else 0.0,
        "alopecia_score": scan.get("alopecia_score", 0.0) if scan else 0.0,
        "acanthosis_nigricans_score": scan.get("acanthosis_nigricans_score", 0.0)
        if scan
        else 0.0,
        "oily_skin_score": scan.get("oily_skin_score", 0.0) if scan else 0.0,
        "hyperandrogenism_confidence": scan.get("hyperandrogenism_confidence", 0.0)
        if scan
        else 0.0,
        "detected_signs": scan.get("detected_signs", []) if scan else [],
    }

    # Calculate Rotterdam score
    result = compute_rotterdam_score(anovulation_result, hyperandrogenism_result)

    # Store the result
    payload = {
        "session_id": body.session_id,
        "score_value": result["risk_percentage"],
        "risk_level": result["overall_risk_level"],
        "rotterdam_criteria_met": result["rotterdam_criteria_met"],
        "criteria_count": result["criteria_count"],
        "detailed_breakdown": result["detailed_breakdown"],
        "recommendation": result["recommendation"],
    }

    saved = supabase.table("risk_scores").insert(payload).execute()

    if not saved.data:
        raise HTTPException(status_code=500, detail="Failed to store risk score")

    return RotterdamRiskResponse(**result)


@router.get("/latest")
def get_latest_risk(session_id: str):
    result = get_latest("risk_scores", session_id)
    if not result:
        return {"message": "No risk score computed yet"}
    return result
