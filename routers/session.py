from fastapi import APIRouter
from db.client import supabase
from models.schemas import SessionResponse

router = APIRouter()


@router.post("/create", response_model=SessionResponse)
def create_session():
    result = supabase.table("sessions").insert({}).execute()
    session_id = result.data[0]["id"]
    return SessionResponse(session_id=session_id)
