from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from config import settings

# Paths that bypass API key / JWT checks (Swagger UI, docs, auth endpoints)
_PUBLIC_PATHS = {"/docs", "/redoc", "/openapi.json", "/"}
_PUBLIC_PREFIXES = ("/auth/",)


class APIKeyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if path in _PUBLIC_PATHS or any(path.startswith(p) for p in _PUBLIC_PREFIXES):
            return await call_next(request)

        api_key = request.headers.get("X-API-Key")
        if not api_key or api_key != settings.api_key:
            return JSONResponse(
                status_code=403,
                content={"detail": "Invalid or missing API key. Provide X-API-Key header."},
            )
        return await call_next(request)
