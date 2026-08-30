from sqlalchemy.orm import Session

from app.core.exceptions import conflict, unauthorized
from app.core.security import create_access_token, hash_password, verify_password
from app.dao.user_dao import create_user, get_user_by_email
from app.models.user import User


def signup(db: Session, name: str, email: str, password: str) -> tuple[User, str]:
    if get_user_by_email(db, email):
        raise conflict("An account with this email already exists")

    user = create_user(db, name=name, email=email, password_hash=hash_password(password))
    token = create_access_token(str(user.id))
    return user, token


def login(db: Session, email: str, password: str) -> tuple[User, str]:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
        raise unauthorized("Invalid email or password")

    token = create_access_token(str(user.id))
    return user, token
