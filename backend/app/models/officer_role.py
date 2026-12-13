from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.officer import Officer
    from app.models.role import Role


class OfficerRole(Base):
    __tablename__ = "officer_roles"

    officer_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("officers.id", ondelete="CASCADE"),
        primary_key=True,
    )
    role_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    officer: Mapped[Officer] = relationship("Officer", back_populates="role_entries")
    role: Mapped[Role] = relationship("Role", back_populates="officer_role_entries")

