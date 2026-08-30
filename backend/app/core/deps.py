from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.exceptions import unauthorized
from app.core.security import decode_access_token
from app.dao.user_dao import get_user_by_id
from app.database import get_db
from app.models.user import User

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: DbSession,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise unauthorized("Missing or invalid Authorization header")

    token = authorization.split(" ", 1)[1]
    subject = decode_access_token(token)
    if subject is None:
        raise unauthorized("Invalid or expired token")

    user = get_user_by_id(db, int(subject))
    if user is None:
        raise unauthorized("User not found")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
