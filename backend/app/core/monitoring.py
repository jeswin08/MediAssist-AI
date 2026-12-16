import json
import logging
import re
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response
from starlette.middleware.base import RequestResponseEndpoint

from .config import get_settings

logger = logging.getLogger("mediassist")
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())
logger.propagate = False
logging.getLogger("uvicorn.access").disabled = True


def preview(text: str) -> str:
    if not get_settings().log_query_text:
        return ""
    if re.search(r"@|bearer|token|password|[\w-]{24,}|\d|report|patient", text, re.I):
        return "[redacted]"
    return text[:100]


async def request_log(request: Request, call_next: RequestResponseEndpoint) -> Response:
    request_id = str(uuid4())
    start = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        status = response.status_code
        return response
    finally:
        logger.info(
            json.dumps(
                {
                    "id": request_id,
                    "method": request.method,
                    "route": getattr(request.scope.get("route"), "path", "unknown"),
                    "status": status,
                    "ms": round(1000 * (perf_counter() - start)),
                }
            )
        )
