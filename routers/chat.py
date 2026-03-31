from fastapi import APIRouter, HTTPException
from models.schemas import ChatRequest, ChatResponse
from services.openai_chat import get_chat_response

router = APIRouter()


@router.post("/", response_model=ChatResponse)
def chat(body: ChatRequest):
    try:
        history = [{"role": m.role, "content": m.content} for m in body.history]
        reply = get_chat_response(body.message, history)
        return ChatResponse(reply=reply)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Chat error: {str(e)}")
