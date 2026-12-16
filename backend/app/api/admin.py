from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import func, select

from app import schemas as s
from app.core.database import DB
from app.core.security import Admin
from app.models import KnowledgeSource, User
from app.models import UsageLog as Log

router = APIRouter(prefix="/admin")


@router.get("/sources", response_model=list[s.KnowledgeSource])
def sources(db: DB, user: Admin) -> list[KnowledgeSource]:
    return list(
        db.scalars(select(KnowledgeSource).order_by(KnowledgeSource.created_at.desc()))
    )


@router.post("/sources", response_model=s.KnowledgeSource, status_code=201)
def add(data: s.Source, db: DB, user: Admin) -> KnowledgeSource:
    row = KnowledgeSource(added_by=user.id, **data.model_dump(mode="json"))
    db.add(row)
    db.commit()
    return row


@router.delete("/sources/{id}", status_code=204)
def delete(id: UUID, db: DB, user: Admin) -> None:
    row = db.get(KnowledgeSource, id)
    if not row:
        raise HTTPException(404, "Source not found")
    db.delete(row)
    db.commit()


@router.get("/usage/log", response_model=list[s.UsageLogEntry])
def log(
    db: DB,
    user: Admin,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    confidence: s.Confidence | Literal[""] = "",
) -> list[Log]:
    query = select(Log)
    if confidence:
        query = query.where(Log.confidence == confidence)
    return list(
        db.scalars(
            query.order_by(Log.created_at.desc(), Log.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )


@router.get("/usage/stats")
def stats(db: DB, user: Admin) -> s.UsageStats:
    today = datetime.now(UTC).date()
    day = func.date(func.timezone("UTC", Log.created_at))
    counts = dict(
        db.execute(
            select(day, func.count())
            .where(day >= today - timedelta(days=6))
            .group_by(day)
        ).all()
    )
    total, avg, unsupported = db.execute(
        select(
            func.count(Log.id),
            func.avg(Log.response_ms),
            func.count().filter(Log.confidence == "insufficient_sources"),
        )
    ).one()
    days = [today - timedelta(days=i) for i in reversed(range(7))]
    return s.UsageStats(
        total_users=db.scalar(select(func.count(User.id))) or 0,
        questions_today=counts.get(today, 0),
        avg_response_ms=round(float(avg or 0), 2),
        insufficient_rate=unsupported / (total or 1),
        questions_per_day=[s.Day(day=d, count=counts.get(d, 0)) for d in days],
        top_topics=[],
    )
