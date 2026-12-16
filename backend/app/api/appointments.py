from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app import schemas as s
from app.core.database import DB
from app.core.security import Current
from app.models import Appointment, Department

router = APIRouter(prefix="/appointments")


@router.post("", status_code=201, response_model=s.Appointment)
def draft(data: s.Draft, user: Current, db: DB) -> Appointment:
    if not db.get(Department, data.department_id):
        raise HTTPException(404, "Department not found")
    row = Appointment(**data.model_dump(), user_id=user.id)
    db.add(row)
    db.commit()
    return row


@router.get("", response_model=list[s.Appointment])
def visits(user: Current, db: DB) -> list[Appointment]:
    return list(
        db.scalars(
            select(Appointment)
            .filter_by(user_id=user.id)
            .order_by(Appointment.created_at.desc())
        )
    )


def transition(id: UUID, user: Current, db: DB, approve: bool) -> Appointment:
    row = db.scalar(
        select(Appointment).filter_by(id=id, user_id=user.id).with_for_update()
    )
    if not row:
        raise HTTPException(404, "Appointment not found")
    if row.status == "cancelled" or approve and row.status != "draft":
        raise HTTPException(409, "Invalid transition")
    row.status = "approved" if approve else "cancelled"
    if approve:
        row.approved_at = datetime.now(UTC)
    db.commit()
    return row


@router.post("/{id}/approve", response_model=s.Appointment)
def approve(id: UUID, user: Current, db: DB) -> Appointment:
    return transition(id, user, db, True)


@router.post("/{id}/cancel", response_model=s.Appointment)
def cancel(id: UUID, user: Current, db: DB) -> Appointment:
    return transition(id, user, db, False)
