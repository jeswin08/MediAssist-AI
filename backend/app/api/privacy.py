from pathlib import Path

from fastapi import APIRouter
from sqlalchemy import delete, select, update

from app import schemas as s
from app.core.database import DB
from app.core.security import Current
from app.models import Appointment, AuditLog, KnowledgeSource, Report, UsageLog

router = APIRouter(prefix="/me")


@router.get("/export")
def export(db: DB, user: Current) -> dict:
    data = {
        "profile": s.User.model_validate(user, from_attributes=True).model_dump(
            mode="json"
        )
    }
    for key, model, schema, owner in [
        ("reports", Report, s.Report, Report.user_id),
        ("appointments", Appointment, s.Appointment, Appointment.user_id),
        ("usage", UsageLog, s.UsageLogEntry, UsageLog.user_id),
        ("audit", AuditLog, s.Audit, AuditLog.actor),
        ("sources", KnowledgeSource, s.KnowledgeSource, KnowledgeSource.added_by),
    ]:
        data[key] = [
            schema.model_validate(row, from_attributes=True).model_dump(mode="json")
            for row in db.scalars(select(model).where(owner == user.id))
        ]
    return data


@router.delete("", status_code=204)
def erase(db: DB, user: Current) -> None:
    paths = list(db.scalars(select(Report.stored_path).filter_by(user_id=user.id)))
    for model in (Appointment, Report, UsageLog):
        db.execute(delete(model).where(model.user_id == user.id))
    db.execute(
        update(KnowledgeSource)
        .where(KnowledgeSource.added_by == user.id)
        .values(added_by=None)
    )
    db.delete(user)
    db.flush()
    for path in paths:
        Path(path).unlink(missing_ok=True)
    db.commit()
