from datetime import datetime, timezone

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import verify_password
from app.models.officer import Officer


def authenticate_officer(
    db: Session,
    identifier: str,
    password: str,
) -> Officer | None:
    statement = (
        select(Officer)
        .options(selectinload(Officer.roles))
        .where(or_(Officer.username == identifier, Officer.email == identifier))
    )
    officer = db.scalar(statement)
    if officer is None or not officer.is_active:
        return None
    if not verify_password(password, officer.password_hash):
        return None

    officer.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(officer)
    return officer

