from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.officer import Officer
    from app.models.officer_role import OfficerRole


class Role(TimestampMixin, Base):
    __tablename__ = "roles"
    __table_args__ = (
        CheckConstraint("length(code) > 0", name="ck_roles_code_not_empty"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    description: Mapped[str | None] = mapped_column(String(512))

    officers: Mapped[list[Officer]] = relationship(
        "Officer",
        secondary="officer_roles",
        back_populates="roles",
        viewonly=True,
    )
    officer_role_entries: Mapped[list[OfficerRole]] = relationship(
        "OfficerRole",
        back_populates="role",
        cascade="all, delete-orphan",
    )

