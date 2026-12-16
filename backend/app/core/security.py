from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.models import User

from .config import get_settings
from .database import DB
from .protection import check_user

settings = get_settings()
hasher = PasswordHasher()


def verify(encoded: str, password: str) -> bool:
    try:
        return hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def create_token(user: User) -> str:
    return jwt.encode(
        dict(
            sub=str(user.id),
            role=user.role,
            exp=datetime.now(UTC) + timedelta(minutes=settings.access_token_minutes),
        ),
        settings.jwt_secret.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def get_current_user(
    request: Request,
    db: DB,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
    ],
) -> User:
    try:
        claims = jwt.decode(
            credentials.credentials if credentials else "",
            settings.jwt_secret.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "role", "exp"]},
        )
        user = db.get(User, UUID(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError, TypeError):
        user = None
    if not user or not user.is_active:
        raise HTTPException(401, "Sign in again")
    check_user(request, str(user.id))
    return user


Current = Annotated[User, Depends(get_current_user)]


def require_role(role: str) -> Callable[..., User]:
    def check(user: Current) -> User:
        if user.role != role:
            raise HTTPException(403, "Access denied")
        return user

    return check


Admin = Annotated[User, Depends(require_role("admin"))]
