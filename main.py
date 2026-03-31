from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from routers import session, cycle, symptoms, scan, risk, chat, nutrition, onboarding

app = FastAPI(title="Ohemaa.ai API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    origin = request.headers.get("origin", "*")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error", "error": str(exc)},
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*"
        }
    )

app.include_router(session.router, prefix="/session", tags=["Session"])
app.include_router(cycle.router, prefix="/cycle", tags=["Cycle"])
app.include_router(symptoms.router, prefix="/symptoms", tags=["Symptoms"])
app.include_router(scan.router, prefix="/scan", tags=["Scan"])
app.include_router(risk.router, prefix="/risk", tags=["Risk"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(nutrition.router, prefix="/nutrition", tags=["Nutrition"])
app.include_router(onboarding.router, prefix="/onboarding", tags=["Onboarding"])


@app.get("/health")
def health():
    return {"status": "ok"}
