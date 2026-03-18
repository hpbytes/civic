import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure project root is importable for ai/, ivr/, notifications/ packages.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from backend.database.db import health_check, init_db
from backend.routes.analytics import router as analytics_router
from backend.routes.complaints import router as complaints_router
from backend.routes.ivr import router as ivr_router
from backend.routes.officers import router as officers_router

app = FastAPI(title="CivicBridge API", version="1.0.0")

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok" if health_check() else "degraded"}


app.include_router(complaints_router)
app.include_router(analytics_router)
app.include_router(officers_router)
app.include_router(ivr_router)
