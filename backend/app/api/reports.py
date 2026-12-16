from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile
from sqlalchemy import select

from app import schemas as s
from app.core.config import get_settings
from app.core.database import DB
from app.core.security import Current
from app.models import Report
from app.services.reports import process
from app.services.validation import validate

router = APIRouter(prefix="/reports")
settings = get_settings()
formats = {
    ".pdf": ("application/pdf", b"%PDF-"),
    ".png": ("image/png", b"\x89PNG\r\n\x1a\n"),
    ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
}
formats[".jpeg"] = formats[".jpg"]


@router.post("", status_code=201, response_model=s.Report)
def upload(tasks: BackgroundTasks, file: UploadFile, user: Current, db: DB) -> Report:
    name = Path(file.filename or "").name
    ext = Path(name).suffix.lower()
    limit = settings.max_upload_mb * 1024**2
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "File too large")
    if (
        ext not in formats
        or formats[ext][0] != file.content_type
        or not data.startswith(formats[ext][1])
    ):
        raise HTTPException(415, "Invalid report format")
    validate(data, ext)
    settings.upload_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = settings.upload_dir / (uuid4().hex + ext)
    report = Report(
        filename=name,
        stored_path=str(path),
        content_type=file.content_type,
        size_bytes=len(data),
        user_id=user.id,
    )
    try:
        path.write_bytes(data)
        db.add(report)
        db.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    tasks.add_task(process, report.id)
    return report


@router.get("", response_model=list[s.Report])
def reports(user: Current, db: DB) -> list[Report]:
    return list(
        db.scalars(
            select(Report)
            .where(Report.user_id == user.id)
            .order_by(Report.created_at.desc())
        )
    )


@router.get("/{id}", response_model=s.Report)
def detail(id: UUID, user: Current, db: DB) -> Report:
    row = db.scalar(select(Report).filter_by(id=id, user_id=user.id))
    if not row:
        raise HTTPException(404, "Report not found")
    return row


@router.delete("/{id}", status_code=204)
def remove(id: UUID, user: Current, db: DB) -> None:
    row = detail(id, user, db)
    Path(row.stored_path).unlink(missing_ok=True)
    db.delete(row)
    db.commit()
