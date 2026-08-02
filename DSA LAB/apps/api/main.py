"""AIGuard control-plane API — Milestone 1 auth foundation."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from aiguard_infrastructure.persistence.db import get_session_factory, init_engine
from aiguard_infrastructure.persistence.seed import seed_auth
from aiguard_shared.config import get_settings
from aiguard_shared.errors import AppError
from aiguard_shared.logging import get_logger, setup_logging
from api.routers import auth as auth_router

logger = get_logger("api")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    settings = get_settings()
    init_engine(settings.database_url)
    factory = get_session_factory()
    async with factory() as session:
        await seed_auth(session, settings)
    logger.info("API startup complete (M1 auth)")
    yield


app = FastAPI(
    title="AIGuard API",
    version="0.1.0",
    description="M1 — Auth + RBAC. Cameras/alerts land in later milestones.",
    lifespan=lifespan,
)

_settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)


@app.exception_handler(AppError)
async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message, "details": exc.details},
    )


@app.get("/health")
async def health() -> dict:
    db_ok = False
    redis_ok = False
    try:
        factory = get_session_factory()
        async with factory() as session:
            await session.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    try:
        import redis.asyncio as redis

        client = redis.from_url(_settings.redis_url)
        try:
            redis_ok = bool(await client.ping())
        finally:
            await client.aclose()
    except Exception:
        redis_ok = False
    status = "ok" if db_ok else "degraded"
    return {
        "status": status,
        "service": "api",
        "postgres": "up" if db_ok else "down",
        "redis": "up" if redis_ok else "down",
    }
