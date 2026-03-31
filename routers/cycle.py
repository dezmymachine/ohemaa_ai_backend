from fastapi import APIRouter, HTTPException
from db.client import supabase
from models.schemas import CycleLogRequest

router = APIRouter()


@router.post("/log")
def log_cycle(body: CycleLogRequest):
    payload = {
        "session_id": body.session_id,
        "cycle_start": str(body.cycle_start),
        "notes": body.notes,
    }

    if body.cycle_end:
        length = (body.cycle_end - body.cycle_start).days
        payload["cycle_end"] = str(body.cycle_end)
        payload["cycle_length_days"] = length
        payload["is_irregular"] = length < 21 or length > 35

    result = supabase.table("cycle_logs").insert(payload).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to insert cycle log")

    return result.data[0]
