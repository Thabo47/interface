from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.verification_run import VerificationRun


class VerificationCheck(TimestampMixin, Base):
    __tablename__ = "verification_checks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('passed', 'failed', 'manual_review', 'not_applicable')",
            name="ck_verification_checks_status",
        ),
        CheckConstraint(
            "severity IN ('info', 'warning', 'error')",
            name="ck_verification_checks_severity",
        ),
        Index(
            "ix_verification_checks_run_code",
            "verification_run_id",
            "check_code",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    verification_run_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("verification_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    check_code: Mapped[str] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(32))
    severity: Mapped[str] = mapped_column(String(16), default="info")
    message: Mapped[str] = mapped_column(String(1024))
    rule_profile_version: Mapped[str] = mapped_column(String(64), default="unconfigured")
    evidence_field_ids: Mapped[str | None] = mapped_column(String(2048))

    verification_run: Mapped[VerificationRun] = relationship(
        "VerificationRun",
        back_populates="verification_checks",
    )

