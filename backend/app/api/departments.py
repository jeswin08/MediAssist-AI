from fastapi import APIRouter, Query

from app import schemas as s
from app.ai.navigation import search
from app.core.database import DB
from app.core.security import Current

router = APIRouter()


@router.get("/departments/search")
def departments(
    user: Current, db: DB, q: str = Query("", max_length=300)
) -> list[s.Department]:
    return search(db, q)
