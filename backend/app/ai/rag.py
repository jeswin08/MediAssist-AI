import json
import re

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.schemas import ChatMessage, ChatResponse

from .llm import generate
from .retriever import Hit, retrieve
from .safety import INJECTION
from .verifier import UNTRUSTED, evidence_overlap, verify

DISCLAIMER = "Informational only. Not medical advice. Consult a doctor."
MISSING = "Insufficient information in the indexed sources. Try a general question about a listed test."


class Answer(BaseModel):
    can_answer: bool
    used_chunk_ids: list[int]
    answer: str


class Rewrite(BaseModel):
    question: str


def standalone(data: ChatMessage) -> str:
    if not data.history:
        return data.message
    result = generate(
        Rewrite,
        UNTRUSTED
        + " Rewrite the last question as a standalone question using history only to resolve references. Never answer it.",
        data.model_dump_json(),
    )
    return result.question[:4000] if result and result.question else data.message


def decline(message: str = MISSING) -> ChatResponse:
    return ChatResponse(
        answer=message,
        citations=[],
        confidence="insufficient_sources",
        disclaimer=DISCLAIMER,
    )


def compose(question: str, hits: list[Hit]) -> tuple[ChatResponse, list[Hit]]:
    hits = [h for h in hits if not re.search(INJECTION, h.content, re.I)]
    if not hits:
        return decline(), []
    context = [dict(id=h.id, title=h.citation.title, text=h.content) for h in hits]
    output = generate(
        Answer,
        UNTRUSTED
        + " Use only the supplied evidence. If it does not directly answer the question, set can_answer false. Otherwise list the integer evidence IDs in used_chunk_ids. In answer, copy one or two complete, relevant plain-language sentences from the evidence. Never put IDs in answer. Never diagnose, prescribe, interpret individual values or recommend treatment.",
        json.dumps({"question": question, "evidence": context}),
    )
    if (
        not output
        or len(output.answer.split()) < 3
        or not output.can_answer
        or not output.used_chunk_ids
    ):
        return decline(), []
    used = [h for h in hits if h.id in output.used_chunk_ids]
    if len(used) != len(set(output.used_chunk_ids)):
        return decline(), []
    # Preserve complete supported sentences only. The final verifier still checks the full response.
    answer = " ".join(
        line
        for line in re.split(r"(?<=[.?!])\s+", output.answer)
        if len(line.split()) >= 3 and evidence_overlap(question, line, used)
    )
    if not answer:
        return decline(), []
    citations = {h.citation.url: h.citation for h in reversed(used)}
    return ChatResponse(
        answer=answer,
        confidence="grounded",
        citations=list(reversed(citations.values())),
        disclaimer=DISCLAIMER,
    ), used


def explain(db: Session, question: str) -> ChatResponse:
    answer, used = compose(question, retrieve(db, question))
    return answer if used and verify(answer.answer, used) else decline()
