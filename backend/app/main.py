"""
FastAPI entry point.

Only /health lives here — it exists so the container has a startup path
and CI has something to assert against.

Register additional routers at the bottom of this file.
"""

import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text

from app.api import favorites
from app.api.alerts import router as alerts_router
from app.api.auth import router as auth_router
from app.api.benchmark import router as benchmark_router
from app.api.market_alerts import router as market_alerts_router
from app.api.models import router as models_router
from app.api.notifications import router as notifications_router
from app.api.reports import router as reports_router
from app.api.sector import router as sector_router
from app.api.stocks import router as stocks_router
from app.services.deployment_config import validate_deployment_config
from app.services.market_data_refresh import (
    get_refresh_interval_seconds,
    run_market_data_refresh,
)

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_deployment_config()
    refresh_task = None
    if _engine is not None:
        interval = get_refresh_interval_seconds()
        refresh_task = asyncio.create_task(run_market_data_refresh(interval))
        log.info("Scheduled market data refresh every %d seconds.", interval)
    try:
        yield
    finally:
        if refresh_task is not None:
            refresh_task.cancel()
            try:
                await refresh_task
            except asyncio.CancelledError:
                pass


app = FastAPI(title="Stock Market Predictor API", version="0.1.1", lifespan=lifespan)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Retry-After"],
)

DATABASE_URL = os.getenv("DATABASE_URL", "")
_engine = create_engine(DATABASE_URL, pool_pre_ping=True) if DATABASE_URL else None


@app.get("/health")
def health() -> dict:
    """Liveness probe. Used by the Docker healthcheck and by CI."""
    db_status = "unconfigured"
    if _engine is not None:
        try:
            with _engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            db_status = "ok"
        except Exception:
            log.warning("Database health check failed.")
            db_status = "error"
    return {"status": "ok", "database": db_status}


@app.get("/ready")
def readiness() -> dict:
    """Readiness probe: check whether PostgreSQL is available."""
    if _engine is None:
        log.warning("Database readiness check failed: not configured.")
        raise HTTPException(status_code=503, detail="Database unavailable")

    try:
        with _engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        log.warning("Database readiness check failed.")
        raise HTTPException(status_code=503, detail="Database unavailable")

    return {"status": "ok", "database": "ok"}


app.include_router(stocks_router)

app.include_router(models_router)

app.include_router(auth_router)

app.include_router(favorites.router)

app.include_router(sector_router)

app.include_router(benchmark_router)

app.include_router(alerts_router)

app.include_router(market_alerts_router)

app.include_router(notifications_router)

app.include_router(reports_router)
