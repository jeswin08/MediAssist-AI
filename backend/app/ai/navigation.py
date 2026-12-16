import re

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas as s
from app.models import Department

from .llm import Unavailable, cfg, embed
from .rag import DISCLAIMER, decline
from .safety import prefilter


def index_departments(db: Session) -> None:
    rows = list(db.scalars(select(Department)))
    if rows:
        vectors = embed([r.name + " " + r.description for r in rows])
        for r, v in zip(rows, vectors, strict=True):
            r.embedding = v
        db.commit()


def search(db: Session, q: str) -> list[s.Department]:
    if prefilter(q):
        return []
    terms = set(re.findall(r"[a-z0-9]+", q.lower())) - set(
        "a an for the which is and what my with to or i in department appointment handles".split()
    )
    scores = {}
    if terms and db.scalar(
        select(Department.id).where(Department.embedding.is_not(None)).limit(1)
    ):
        try:
            vector = embed([q], True)[0]
            scores = dict(
                db.execute(
                    select(
                        Department.id, 1 - Department.embedding.cosine_distance(vector)
                    ).where(Department.embedding.is_not(None))
                ).all()
            )
        except Unavailable:
            pass
    ranked = []
    for row in db.scalars(select(Department).order_by(Department.name)):
        words = (row.name + " " + row.keywords + " " + row.description).lower()
        matches = sorted(
            t for t in terms if t in words.split() or (len(t) > 2 and t in words)
        )
        similarity = scores.get(row.id, 0)
        if terms and not matches and similarity < max(0.6, cfg.min_similarity):
            continue
        item = s.Department.model_validate(row, from_attributes=True)
        item.reason = "matched: " + (
            ", ".join(matches) or ("related description" if terms else "directory")
        )
        ranked.append((len(matches) + similarity, item))
    return [r for _, r in sorted(ranked, key=lambda p: -p[0])]


def navigate(db: Session, q: str, appointment: bool) -> s.ChatResponse:
    @tool
    def search_departments(topic: str) -> list[s.Department]:
        """Find directory matches for a general topic."""
        return search(db, topic)

    @tool
    def prepare_appointment_draft(department_id: str) -> s.Proposal:
        """Propose a department from the search. Never write to storage."""
        row = next(r for r in matches if str(r.id) == department_id)
        return s.Proposal(
            department_id=row.id,
            department=row.name,
            reason=f"General visit with {row.name}",
        )

    matches = search_departments.invoke({"topic": q})
    if not matches or (
        appointment
        and not re.search(
            r"\b(?!appointment|book|visit|request|schedule|please|an|a|how|do|i|for|help|me|make|prepare)\w{3,}",
            q.lower(),
        )
    ):
        return decline("Please specify a department or choose one in Find Care.")
    row = matches[0]
    action = (
        prepare_appointment_draft.invoke({"department_id": str(row.id)})
        if appointment
        else None
    )
    citation = s.Citation(
        title=row.source_title,
        publisher="Department directory",
        url=str(row.source_url),
        snippet=row.description,
    )
    return s.ChatResponse(
        answer=f"{row.name} — {row.description} ({row.reason}).",
        confidence="grounded",
        disclaimer=DISCLAIMER,
        citations=[citation],
        proposed_action=action,
    )
