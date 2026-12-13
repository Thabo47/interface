from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.officer import Officer
    from app.models.ocr_run import OcrRun
    from app.models.submitted_document import SubmittedDocument
    from app.models.verification_check import VerificationCheck


class VerificationRun(TimestampMixin, Base):
    __tablename__ = "verification_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('queued', 'processing', 'completed', 'failed', 'cancelled')",
            name="ck_verification_runs_status",
        ),
        CheckConstraint(
            "overall_result IS NULL OR overall_result IN "
            "('rules_passed', 'manual_review_required', 'failed_rules', "
            "'incomplete', 'processing_failed')",
            name="ck_verification_runs_overall_result",
        ),
        Index(
            "ix_verification_runs_officer_created",
            "officer_id",
            "created_at",
        ),
        Index(
            "ix_verification_runs_document_created",
            "submitted_document_id",
            "created_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    submitted_document_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("submitted_documents.id", ondelete="CASCADE"),
        nullable=False,
    )
    officer_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("officers.id", ondelete="RESTRICT"),
        nullable=False,
    )
    correlation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        unique=True,
        default=uuid4,
    )
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    overall_result: Mapped[str | None] = mapped_column(String(32))
    engine_profile_version: Mapped[str] = mapped_column(String(64), default="unconfigured")
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    failure_reason: Mapped[str | None] = mapped_column(String(1024))

    submitted_document: Mapped[SubmittedDocument] = relationship(
        "SubmittedDocument",
        back_populates="verification_runs",
    )
    officer: Mapped[Officer] = relationship(
        "Officer",
        back_populates="verification_runs",
    )
    ocr_runs: Mapped[list[OcrRun]] = relationship(
        "OcrRun",
        back_populates="verification_run",
        cascade="all, delete-orphan",
    )
    verification_checks: Mapped[list[VerificationCheck]] = relationship(
        "VerificationCheck",
        back_populates="verification_run",
        cascade="all, delete-orphan",
    )

