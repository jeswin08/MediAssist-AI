from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.ai import llm
from app.api import admin, appointments, auth, chat, departments, privacy, reports
from app.core.config import get_settings
from app.core.limits import SizeGuard
from app.core.monitoring import request_log
from app.core.protection import protect

settings = get_settings()

app = FastAPI(
    title="MediAssist AI",
    **(
        {"docs_url": None, "redoc_url": None, "openapi_url": None}
        if settings.app_env == "production"
        else {}
    ),
)
app.add_middleware(SizeGuard, limit=settings.max_upload_mb * 1024**2 + 65536)
for domain in (admin, appointments, auth, chat, departments, privacy, reports):
    app.include_router(
        domain.router, prefix="/api/v1", tags=[domain.__name__.split(".")[-1]]
    )


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "Invalid request fields"}, 422)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(llm.Unavailable)
async def offline(request: Request, exc: llm.Unavailable) -> JSONResponse:
    return JSONResponse(
        {
            "detail": "AI services are unavailable. Check Ollama and the configured models, then retry."
        },
        503,
    )


@app.get("/health/ai")
def ai_health() -> dict[str, bool]:
    return llm.health()


app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)
app.middleware("http")(protect)
app.middleware("http")(request_log)
