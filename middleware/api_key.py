from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from config import settings

# Paths that bypass API key auth (Swagger UI, docs)
_PUBLIC_PATHS = {"/docs", "/redoc", "/openapi.json", "/"}


class APIKeyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in _PUBLIC_PATHS:
            return await call_next(request)

        api_key = request.headers.get("X-API-Key")
        if not api_key or api_key != settings.api_key:
            return JSONResponse(
                status_code=403,
                content={"detail": "Invalid or missing API key. Provide X-API-Key header."},
            )
        return await call_next(request)
