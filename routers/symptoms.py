from fastapi import APIRouter, HTTPException
from db.client import supabase
from models.schemas import SymptomLogRequest

router = APIRouter()


@router.post("/log")
def log_symptoms(body: SymptomLogRequest):
    payload = {
        "session_id": body.session_id,
        "has_acne": body.has_acne,
        "has_hair_loss": body.has_hair_loss,
        "has_weight_gain": body.has_weight_gain,
        "has_fatigue": body.has_fatigue,
        "has_mood_swings": body.has_mood_swings,
        "bmi": body.bmi,
        "notes": body.notes,
    }

    result = supabase.table("symptom_logs").insert(payload).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to insert symptom log")

    return result.data[0]
