from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models  # noqa: F401  (ensures models are registered before create_all)
from app.routers import auth_router, mood, journal, phq9, gad7, risk, insights, organization

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MindScope AI",
    description="AI-powered mental health screening, mood tracking, and privacy-first analytics API.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(mood.router)
app.include_router(journal.router)
app.include_router(phq9.router)
app.include_router(gad7.router)
app.include_router(risk.router)
app.include_router(insights.router)
app.include_router(organization.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "MindScope AI API"}
