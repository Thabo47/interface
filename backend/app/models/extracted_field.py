from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, Float, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.ocr_run import OcrRun


class ExtractedField(TimestampMixin, Base):
    __tablename__ = "extracted_fields"
    __table_args__ = (
        CheckConstraint(
            "status IN ('extracted', 'missing', 'unreadable', 'absent', "
            "'not_applicable')",
            name="ck_extracted_fields_status",
        ),
        CheckConstraint(
            "confidence IS NULL OR (confidence >= 0 AND confidence <= 100)",
            name="ck_extracted_fields_confidence",
        ),
        CheckConstraint(
            "validation_status IN ('pending', 'valid', 'invalid', 'not_applicable')",
            name="ck_extracted_fields_validation_status",
        ),
        Index(
            "ix_extracted_fields_ocr_field",
            "ocr_run_id",
            "field_code",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    ocr_run_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ocr_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    field_code: Mapped[str] = mapped_column(String(128))
    raw_text: Mapped[str | None] = mapped_column(String(2048))
    normalized_value: Mapped[str | None] = mapped_column(String(2048))
    confidence: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32), default="missing")
    region_profile: Mapped[str | None] = mapped_column(String(128))
    validation_status: Mapped[str] = mapped_column(String(32), default="pending")
    validation_message: Mapped[str | None] = mapped_column(String(1024))

    ocr_run: Mapped[OcrRun] = relationship(
        "OcrRun",
        back_populates="extracted_fields",
    )

