from fastapi import FastAPI
from sqlalchemy import text
from backend.app.api.impact_reports import router as reports_router
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.db.session import engine
from backend.app.api.analysis_jobs import router as jobs_router


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Pre-deployment Capacity and Infrastructure Efficiency Engine",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(jobs_router, prefix="/api/v1")
app.include_router(reports_router, prefix="/api/v1")

@app.get("/")
def root():
    return {
        "application": settings.app_name,
        "version": settings.app_version,
    }


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }

# Prometheus monitoring
from backend.app.core.metrics import (
    metrics_middleware,
    prometheus_metrics,
)

app.middleware("http")(metrics_middleware)

app.add_api_route('/metrics',
    prometheus_metrics,
    methods=["GET"],
    include_in_schema=False,
)
