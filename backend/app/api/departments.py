from fastapi import APIRouter
from sqlalchemy import or_, select

from app import schemas as s
from app.core.database import DB
from app.core.security import Current
from app.models import Department

router = APIRouter()


@router.get("/departments/search", response_model=list[s.Department])
def search(user: Current, db: DB, q: str = "") -> list[Department]:
    return list(
        db.scalars(
            select(Department)
            .where(
                or_(
                    *(
                        col.icontains(q.strip(), autoescape=True)
                        for col in (
                            Department.name,
                            Department.description,
                            Department.keywords,
                        )
                    )
                )
            )
            .order_by(Department.name)
        )
    )
