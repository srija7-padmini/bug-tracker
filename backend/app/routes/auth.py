from fastapi import APIRouter, status

from app.core.deps import DbSession
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse
from app.services.auth_service import login, signup

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup_route(payload: SignupRequest, db: DbSession):
    user, token = signup(db, payload.name, payload.email, payload.password)
    return TokenResponse(access_token=token, user=user)


@router.post("/login", response_model=TokenResponse)
def login_route(payload: LoginRequest, db: DbSession):
    user, token = login(db, payload.email, payload.password)
    return TokenResponse(access_token=token, user=user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_route():
    # JWT auth is stateless; logout simply instructs the client to discard its token.
    return None
