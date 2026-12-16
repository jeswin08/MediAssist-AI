from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import admin, appointments, auth, chat, departments, reports
from app.core.config import get_settings
from app.core.limits import SizeGuard

settings = get_settings()

app = FastAPI(title="MediAssist AI")
app.add_middleware(SizeGuard, limit=settings.max_upload_mb * 1024**2 + 65536)
for domain in (admin, appointments, auth, chat, departments, reports):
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
