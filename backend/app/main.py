from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import Base, engine
from app.routers import health, consent, triage, cases, review, audit, sync
from app.seed import seed

Base.metadata.create_all(bind=engine)
try:
    seed()
except Exception:
    pass

app = FastAPI(title="ScamSaathi API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(consent.router)
app.include_router(triage.router)
app.include_router(cases.router)
app.include_router(review.router)
app.include_router(audit.router)
app.include_router(sync.router)