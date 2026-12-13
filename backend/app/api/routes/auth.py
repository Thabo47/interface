from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_officer
from app.auth.service import authenticate_officer
from app.core.config import settings
from app.core.errors import unauthorized
from app.core.security import create_access_token
from app.db.session import get_db
from app.models.officer import Officer
from app.schemas.auth import LoginRequest, OfficerResponse, TokenResponse


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    officer = authenticate_officer(db, request.username, request.password)
    if officer is None:
        raise unauthorized("Invalid username or password.")

    roles = sorted(role.code for role in officer.roles)
    return TokenResponse(
        access_token=create_access_token(officer.id, roles),
        expires_in_minutes=settings.access_token_expire_minutes,
    )


@router.get("/me", response_model=OfficerResponse)
def me(
    current_officer: Officer = Depends(get_current_officer),
) -> OfficerResponse:
    return OfficerResponse(
        id=current_officer.id,
        username=current_officer.username,
        email=current_officer.email,
        full_name=current_officer.full_name,
        is_active=current_officer.is_active,
        roles=sorted(role.code for role in current_officer.roles),
    )

