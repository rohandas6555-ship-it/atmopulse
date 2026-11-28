"""FastAPI application factory for AtmoPulse Urban Air Quality Advisor."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.config.settings import Settings, load_settings
from src.lib.cache import BoundedTTLCache
from src.lib.logger import get_logger, log_event
from src.middleware.body_limit import BodySizeLimitMiddleware
from src.middleware.error_handler import register_error_handlers
from src.middleware.rate_limit import SlidingWindowRateLimiter
from src.middleware.request_context import RequestContextMiddleware, TelemetryStore
from src.middleware.security_headers import SecurityHeadersMiddleware
from src.repositories.plan_repo import SQLitePlanRepository
from src.routes.action_plan import build_action_plan_router
from src.routes.air_quality import router as air_quality_router
from src.routes.exposure import router as exposure_router
from src.routes.health import router as health_router
from src.routes.history import router as history_router
from src.routes.metrics import router as metrics_router
from src.services.ai_advisor import ActionPlanService

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
_LOGGER = get_logger("atmopulse.lifecycle")


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Emit lifecycle events and release persistence resources on shutdown."""
    log_event(_LOGGER, "app_startup", service=app.title, version=app.version)
    yield
    app.state.repo.close()
    log_event(_LOGGER, "app_shutdown", service=app.title)


def create_app(
    settings: Settings | None = None,
    db_path: str | None = None,
) -> FastAPI:
    """Construct and wire the AtmoPulse FastAPI application."""
    load_dotenv()
    cfg = settings or load_settings()
    resolved_db: str = db_path or os.getenv("ATMOPULSE_DB_PATH") or "data/atmopulse.db"

    app = FastAPI(
        title="AtmoPulse — Urban Air Quality & Exposure Advisor",
        version="4.1.0",
        description="Bilingual micro-modular urban smog intelligence, CADR & AI action planner.",
        lifespan=_lifespan,
    )
    repo = SQLitePlanRepository(resolved_db)
    metrics_store = TelemetryStore()
    cache: BoundedTTLCache[dict[str, Any]] = BoundedTTLCache(
        max_size=cfg.cache_max_size,
        ttl_seconds=float(cfg.cache_ttl_seconds),
    )
    advisor = ActionPlanService(cfg, cache, repo)
    limiter = SlidingWindowRateLimiter(max_requests=cfg.rate_limit_per_minute)

    app.state.repo = repo
    app.state.metrics = metrics_store
    app.state.advisor = advisor

    app.add_middleware(RequestContextMiddleware, metrics=metrics_store)
    app.add_middleware(BodySizeLimitMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    register_error_handlers(app)

    app.include_router(health_router)
    app.include_router(metrics_router)
    app.include_router(history_router)
    app.include_router(air_quality_router)
    app.include_router(exposure_router)
    app.include_router(build_action_plan_router(advisor, limiter))

    if STATIC_DIR.exists():
        app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")

    return app


app = create_app()
