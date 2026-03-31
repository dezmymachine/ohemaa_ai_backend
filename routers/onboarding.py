from fastapi import APIRouter, HTTPException
from db.client import supabase
from models.schemas import (
    UserProfileRequest,
    UserProfileResponse,
    PeriodLogRequest,
    PeriodLogResponse,
    SymptomLogRequest,
    SleepLogRequest,
)

router = APIRouter()


@router.post("/profile", response_model=UserProfileResponse)
def save_profile(body: UserProfileRequest):
    # Calculate BMI if weight and height provided
    bmi = None
    if body.weight_kg and body.height_cm and body.height_cm > 0:
        bmi = round(body.weight_kg / ((body.height_cm / 100) ** 2), 1)

    payload = body.model_dump()
    payload["bmi"] = bmi

    # Upsert based on session_id
    existing = (
        supabase.table("user_profiles")
        .select("*")
        .eq("session_id", body.session_id)
        .execute()
    )
    if existing.data:
        result = (
            supabase.table("user_profiles")
            .update(payload)
            .eq("session_id", body.session_id)
            .execute()
        )
    else:
        result = supabase.table("user_profiles").insert(payload).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to save profile")

    return UserProfileResponse(**result.data[0])


@router.get("/profile", response_model=UserProfileResponse)
def get_profile(session_id: str):
    result = (
        supabase.table("user_profiles")
        .select("*")
        .eq("session_id", session_id)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return UserProfileResponse(**result.data[0])


@router.post("/period-log", response_model=PeriodLogResponse)
def log_period(body: PeriodLogRequest):
    payload = body.model_dump()
    # Convert date to string for Supabase
    if payload.get("period_start_date"):
        payload["period_start_date"] = str(payload["period_start_date"])
    if payload.get("period_end_date"):
        payload["period_end_date"] = str(payload["period_end_date"])
    result = supabase.table("period_logs").insert(payload).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to log period")
    return PeriodLogResponse(**result.data[0])


@router.get("/periods")
def get_periods(session_id: str):
    result = (
        supabase.table("period_logs").select("*").eq("session_id", session_id).execute()
    )
    return result.data if result.data else []


@router.post("/symptoms")
def log_symptoms(body: SymptomLogRequest):
    payload = body.model_dump()
    result = supabase.table("symptom_logs").insert(payload).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to log symptoms")
    return result.data[0]


@router.post("/sleep")
def log_sleep(body: SleepLogRequest):
    payload = body.model_dump()
    result = supabase.table("symptom_logs").insert(payload).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to log sleep data")
    return result.data[0]
