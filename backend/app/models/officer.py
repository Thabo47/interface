from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.audit_event import AuditEvent
    from app.models.officer_role import OfficerRole
    from app.models.role import Role
    from app.models.submitted_document import SubmittedDocument
    from app.models.verification_run import VerificationRun


class Officer(TimestampMixin, Base):
    __tablename__ = "officers"
    __table_args__ = (
        CheckConstraint("length(username) > 0", name="ck_officers_username_not_empty"),
        CheckConstraint("length(full_name) > 0", name="ck_officers_full_name_not_empty"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    username: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    roles: Mapped[list[Role]] = relationship(
        "Role",
        secondary="officer_roles",
        back_populates="officers",
        viewonly=True,
    )
    role_entries: Mapped[list[OfficerRole]] = relationship(
        "OfficerRole",
        back_populates="officer",
        cascade="all, delete-orphan",
    )
    submitted_documents: Mapped[list[SubmittedDocument]] = relationship(
        "SubmittedDocument",
        back_populates="officer",
    )
    verification_runs: Mapped[list[VerificationRun]] = relationship(
        "VerificationRun",
        back_populates="officer",
    )
    audit_events: Mapped[list[AuditEvent]] = relationship(
        "AuditEvent",
        back_populates="officer",
    )

