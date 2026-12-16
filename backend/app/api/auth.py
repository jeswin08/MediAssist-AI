from hashlib import sha256
from secrets import token_urlsafe

from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app import schemas as s
from app.core.database import DB
from app.core.protection import failures
from app.core.security import Current, create_token, hasher, verify
from app.models import User

router = APIRouter(prefix="/auth")
dummy = hasher.hash(token_urlsafe())


def response(user: User) -> s.AuthResponse:
    return s.AuthResponse(
        access_token=create_token(user),
        user=s.User.model_validate(user, from_attributes=True),
    )


@router.post("/register", status_code=201)
def register(data: s.Register, db: DB) -> s.AuthResponse:
    user = User(
        email=data.email.lower(),
        hashed_password=hasher.hash(data.password),
        name=data.name,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Unable to register")
    return response(user)


@router.post("/login")
def login(data: s.Credentials, db: DB) -> s.AuthResponse:
    key = sha256(data.email.lower().encode()).hexdigest()
    if not failures.check(key, 5, False):
        raise HTTPException(429, "Please retry in one minute")
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if (
        not verify(user.hashed_password if user else dummy, data.password)
        or not user
        or not user.is_active
    ):
        failures.check(key, 5)
        raise HTTPException(401, "Invalid credentials")
    return response(user)


@router.get("/me", response_model=s.User)
def me(user: Current) -> User:
    return user
