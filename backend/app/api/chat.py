from time import perf_counter

from fastapi import APIRouter

from app.ai.graph import run
from app.core.database import DB
from app.core.monitoring import preview
from app.core.security import Current
from app.models import UsageLog
from app.schemas import ChatMessage, ChatResponse

router = APIRouter()


@router.post("/chat")
def chat(data: ChatMessage, user: Current, db: DB) -> ChatResponse:
    start = perf_counter()
    state = run(db, data)
    result = state["result"]
    db.add(
        UsageLog(
            user_id=user.id,
            query_text=preview(data.message),
            confidence=result.confidence,
            response_ms=round((perf_counter() - start) * 1000),
            flagged=state["flagged"],
            trace={
                **{k: state[k] for k in ("route", "timings", "verified", "retries")},
                "review": result.answer
                if state["flagged"] and result.confidence == "insufficient_sources"
                else None,
            },
        )
    )
    db.commit()
    return result
