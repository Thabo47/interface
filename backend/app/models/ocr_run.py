from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.extracted_field import ExtractedField
    from app.models.verification_run import VerificationRun


class OcrRun(TimestampMixin, Base):
    __tablename__ = "ocr_runs"
    __table_args__ = (
        CheckConstraint(
            "status IN ('queued', 'processing', 'completed', 'failed')",
            name="ck_ocr_runs_status",
        ),
        CheckConstraint(
            "summary_confidence IS NULL OR "
            "(summary_confidence >= 0 AND summary_confidence <= 100)",
            name="ck_ocr_runs_summary_confidence",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    verification_run_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("verification_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    engine_name: Mapped[str] = mapped_column(String(64), default="tesseract")
    engine_version: Mapped[str | None] = mapped_column(String(64))
    profile_version: Mapped[str] = mapped_column(String(64), default="unconfigured")
    raw_output_ref: Mapped[str | None] = mapped_column(String(512))
    tsv_output_ref: Mapped[str | None] = mapped_column(String(512))
    summary_confidence: Mapped[float | None] = mapped_column(Float)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(String(1024))

    verification_run: Mapped[VerificationRun] = relationship(
        "VerificationRun",
        back_populates="ocr_runs",
    )
    extracted_fields: Mapped[list[ExtractedField]] = relationship(
        "ExtractedField",
        back_populates="ocr_run",
        cascade="all, delete-orphan",
    )

