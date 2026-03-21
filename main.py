from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import create_all_tables
from job_queue.producer import close_pool
from job_queue.redis_client import close_redis
from middleware.api_key import APIKeyMiddleware
from routers import ai as ai_router
from routers import auth as auth_router
from routers import dashboard as dashboard_router
from routers import otp as otp_router
from routers import rules as rules_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_all_tables()
    yield
    await close_pool()
    await close_redis()


app = FastAPI(
    title="Smart OTP Rule Engine API",
    description=(
        "Event-driven OTP processing backend with user accounts, rule engine, "
        "Redis job queue, async workers, webhook delivery, and AI-powered rule detection.\n\n"
        "**Auth:** Register via `/auth/register`, login via `/auth/login` to get a JWT Bearer token."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# Middleware - public paths: /docs, /redoc, /openapi.json, /, /auth/*
app.add_middleware(APIKeyMiddleware)

# Routers
app.include_router(auth_router.router)
app.include_router(dashboard_router.router)
app.include_router(ai_router.router)
app.include_router(otp_router.router)
app.include_router(rules_router.router)


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "service": "Smart OTP Rule Engine", "version": "2.0.0"}
