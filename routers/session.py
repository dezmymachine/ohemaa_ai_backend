from fastapi import APIRouter, Response
from fastapi.responses import JSONResponse
from db.client import supabase
from models.schemas import SessionResponse

router = APIRouter()


@router.options("/create")
def create_session_options(response: Response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "POST"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return {"status": "ok"}


@router.post("/create", response_model=SessionResponse)
def create_session(response: Response):
    try:
        result = supabase.table("sessions").insert({}).execute()
        if not result.data:
            return JSONResponse(
                status_code=500,
                content={"detail": "Failed to create session"},
                headers={"Access-Control-Allow-Origin": "*"},
            )
        session_id = result.data[0]["id"]
        response.headers["Access-Control-Allow-Origin"] = "*"
        return SessionResponse(session_id=session_id)
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"detail": str(e)},
            headers={"Access-Control-Allow-Origin": "*"},
        )
