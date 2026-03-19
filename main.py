from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import create_all_tables
from middleware.api_key import APIKeyMiddleware
from routers import otp as otp_router
from routers import rules as rules_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB tables on startup."""
    await create_all_tables()
    yield


app = FastAPI(
    title="Programmable OTP + Rule Engine API",
    description=(
        "An event-driven backend that receives OTP messages, extracts structured data, "
        "evaluates user-defined rules, and triggers webhook actions on matches.\n\n"
        "**Authentication:** All endpoints (except `/docs`, `/redoc`, `/openapi.json`) "
        "require the `X-API-Key` header."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Middleware 
app.add_middleware(APIKeyMiddleware)

# Routers
app.include_router(otp_router.router)
app.include_router(rules_router.router)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "OTP Rule Engine API", "version": "1.0.0"}
