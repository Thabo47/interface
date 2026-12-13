from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.security import hash_password
from app.models.officer import Officer
from app.models.officer_role import OfficerRole
from app.models.role import Role


def create_officer(
    db: Session,
    *,
    username: str = "test.officer",
    password: str = "StrongTestPassword123!",
    role_codes: tuple[str, ...] = ("officer",),
) -> Officer:
    officer = Officer(
        username=username,
        email=f"{username}@example.test",
        full_name="Test Officer",
        password_hash=hash_password(password),
        is_active=True,
    )
    db.add(officer)
    db.flush()

    for role_code in role_codes:
        role = db.scalar(select(Role).where(Role.code == role_code))
        if role is None:
            role = Role(
                code=role_code,
                name=f"Test {role_code}",
                description="Test role",
            )
            db.add(role)
            db.flush()
        db.add(OfficerRole(officer_id=officer.id, role_id=role.id))

    db.commit()
    statement = (
        select(Officer)
        .options(selectinload(Officer.roles))
        .where(Officer.id == officer.id)
    )
    return db.scalar(statement)

