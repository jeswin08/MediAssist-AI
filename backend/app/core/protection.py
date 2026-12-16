from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request, Response
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import JSONResponse

from .config import get_settings


class Window:
    def __init__(self) -> None:
        self.buckets: dict[str, deque[float]] = {}
        self.lock = Lock()

    def check(self, key: str, limit: int, record: bool = True) -> bool:
        with self.lock:
            now = monotonic()
            if len(self.buckets) > 10000:
                self.buckets = {
                    k: v for k, v in self.buckets.items() if v and v[-1] > now - 60
                }
                if len(self.buckets) > 10000 and key not in self.buckets:
                    return False
            items = self.buckets.setdefault(key, deque())
            while items and items[0] <= now - 60:
                items.popleft()
            if len(items) >= limit:
                return False
            if record:
                items.append(now)
            return True


traffic = Window()
failures = Window()


def rate(path: str) -> int:
    if path in ("/api/v1/auth/login", "/api/v1/auth/register"):
        return 8
    if path == "/api/v1/chat":
        return 24
    if path in ("/api/v1/reports", "/api/v1/admin/sources") or path.endswith(
        "/reindex"
    ):
        return 12
    return 0


def check_user(request: Request, user: str) -> None:
    path = request.url.path.rstrip("/")
    limit = rate(path)
    if (
        request.method == "POST"
        and limit
        and not traffic.check(f"user:{user}:{limit}", limit)
    ):
        raise HTTPException(429, "Please retry in one minute")


async def protect(request: Request, call_next: RequestResponseEndpoint) -> Response:
    path = request.url.path.rstrip("/")
    limit = rate(path)
    ip = request.client.host if request.client else "unknown"
    if (
        request.method == "POST"
        and limit
        and not traffic.check(f"ip:{ip}:{path if limit == 8 else limit}", limit)
    ):
        response = JSONResponse({"detail": "Please retry in one minute"}, 429)
    else:
        response = await call_next(request)
    response.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store",
        }
    )
    prod = get_settings().app_env == "production"
    if prod or path not in ("/docs", "/redoc", "/docs/oauth2-redirect"):
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        )
    if prod:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response
