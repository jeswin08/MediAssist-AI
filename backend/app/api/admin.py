from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal
from uuid import UUID

from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
)
from sqlalchemy import func, select

from app import schemas as s
from app.core.config import get_settings
from app.core.database import DB
from app.core.security import Admin
from app.models import AuditLog, KnowledgeSource, User
from app.models import UsageLog as Log
from app.services.documents import store
from app.services.ingestion import ingest
from app.services.metrics import monitoring
from app.services.validation import validate

router = APIRouter(prefix="/admin")


@router.get("/sources", response_model=list[s.KnowledgeSource])
def sources(db: DB, user: Admin) -> list[KnowledgeSource]:
    return list(
        db.scalars(select(KnowledgeSource).order_by(KnowledgeSource.created_at.desc()))
    )


@router.post("/sources", response_model=s.KnowledgeSource, status_code=201)
def add(
    db: DB,
    user: Admin,
    tasks: BackgroundTasks,
    title: s.Text = Form(),
    publisher: s.Text = Form(),
    url: str = Form(""),
    file: UploadFile | None = File(None),
) -> KnowledgeSource:
    if bool(url) == bool(file):
        raise HTTPException(422, "Choose a URL or file")
    path = None
    if file:
        ext = Path(file.filename or "").suffix.lower()
        limit = get_settings().max_upload_mb * 1024**2
        data = file.file.read(limit + 1)
        if ext not in (".txt", ".md", ".pdf") or len(data) > limit or not data:
            raise HTTPException(415, "Invalid document")
        if (
            file.content_type
            not in (
                {
                    ".pdf": {"application/pdf"},
                    ".txt": {"text/plain"},
                    ".md": {"text/markdown", "text/plain", "application/octet-stream"},
                }[ext]
            )
        ):
            raise HTTPException(415, "Invalid media type")
        validate(data, ext)
        path = store(data, ext)
        url = "local://uploads/" + path.name
    else:
        try:
            url = str(
                s.Source(title=title, publisher=publisher, type="Web", url=url).url
            )
        except ValueError:
            raise HTTPException(422, "Invalid URL")
    row = KnowledgeSource(
        title=title,
        publisher=publisher,
        type="File" if file else "Web",
        url=url,
        stored_path=str(path) if path else None,
        added_by=user.id,
    )
    db.add(row)
    db.flush()
    db.add(AuditLog(actor=user.id, source_id=row.id, action="add"))
    db.commit()
    tasks.add_task(ingest, row.id)
    return row


@router.post("/sources/{id}/reindex", response_model=s.KnowledgeSource, status_code=202)
def reindex(id: UUID, db: DB, user: Admin, tasks: BackgroundTasks) -> KnowledgeSource:
    row = db.get(KnowledgeSource, id)
    if not row:
        raise HTTPException(404, "Source not found")
    row.status = "pending"
    db.flush()
    db.add(AuditLog(actor=user.id, source_id=row.id, action="reindex"))
    db.commit()
    tasks.add_task(ingest, id)
    return row


@router.delete("/sources/{id}", status_code=204)
def delete(id: UUID, db: DB, user: Admin) -> None:
    row = db.get(KnowledgeSource, id)
    if not row:
        raise HTTPException(404, "Source not found")
    db.delete(row)
    db.flush()
    db.add(AuditLog(actor=user.id, source_id=row.id, action="delete"))
    db.commit()
    if row.type == "File" and row.stored_path:
        Path(row.stored_path).unlink(missing_ok=True)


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
        **monitoring(db),
    )


@router.get("/audit", response_model=list[s.Audit])
def audit(db: DB, user: Admin) -> list[AuditLog]:
    return list(
        db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100))
    )
