from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import forbidden, unauthorized
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.officer import Officer


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_officer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Officer:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized()

    try:
        payload = decode_access_token(credentials.credentials)
        officer_id = UUID(str(payload["sub"]))
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise unauthorized("The access token is invalid or expired.") from None

    statement = (
        select(Officer)
        .options(selectinload(Officer.roles))
        .where(Officer.id == officer_id)
    )
    officer = db.scalar(statement)
    if officer is None or not officer.is_active:
        raise unauthorized("The officer account is unavailable.")
    return officer


def require_roles(*required_roles: str):
    required = set(required_roles)

    def role_dependency(
        current_officer: Officer = Depends(get_current_officer),
    ) -> Officer:
        officer_roles = {role.code for role in current_officer.roles}
        if not officer_roles.intersection(required):
            raise forbidden()
        return current_officer

    return role_dependency

