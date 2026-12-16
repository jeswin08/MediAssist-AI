from time import perf_counter

from fastapi import APIRouter

from app.ai.safety import prefilter
from app.core.database import DB
from app.core.security import Current
from app.models import UsageLog
from app.schemas import ChatMessage, ChatResponse

router = APIRouter()


@router.post("/chat")
def chat(data: ChatMessage, user: Current, db: DB) -> ChatResponse:
    start = perf_counter()
    refusal = prefilter(data.message)
    result = ChatResponse(
        answer=refusal
        or "Insufficient information. The knowledge assistant is not connected yet.",
        confidence="insufficient_sources",
        citations=[],
        disclaimer="Informational only. Not medical advice. Consult a doctor.",
    )
    db.add(
        UsageLog(
            user_id=user.id,
            query_text=data.message,
            confidence=result.confidence,
            response_ms=round((perf_counter() - start) * 1000),
            flagged=bool(refusal),
        )
    )
    db.commit()
    return result
