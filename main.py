from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import session, cycle, symptoms, scan, risk, chat, nutrition, onboarding

app = FastAPI(title="Ohemaa.ai API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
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
