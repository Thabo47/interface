from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.document_type import DocumentType
    from app.models.officer import Officer
    from app.models.verification_run import VerificationRun


class SubmittedDocument(TimestampMixin, Base):
    __tablename__ = "submitted_documents"
    __table_args__ = (
        CheckConstraint("file_size_bytes > 0", name="ck_submitted_documents_file_size"),
        CheckConstraint(
            "length(file_hash_sha256) = 64",
            name="ck_submitted_documents_file_hash",
        ),
        CheckConstraint(
            "status IN ('uploaded', 'processing', 'completed', 'failed', 'deleted')",
            name="ck_submitted_documents_status",
        ),
        Index(
            "ix_submitted_documents_officer_created",
            "officer_id",
            "created_at",
        ),
        Index(
            "ix_submitted_documents_document_type_created",
            "document_type_id",
            "created_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    officer_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("officers.id", ondelete="RESTRICT"),
        nullable=False,
    )
    document_type_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("document_types.id", ondelete="RESTRICT"),
        nullable=False,
    )
    private_storage_ref: Mapped[str] = mapped_column(String(512), unique=True)
    file_hash_sha256: Mapped[str] = mapped_column(String(64), index=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(128))
    file_size_bytes: Mapped[int] = mapped_column(Integer)
    page_count: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32), default="uploaded", index=True)

    officer: Mapped[Officer] = relationship(
        "Officer",
        back_populates="submitted_documents",
    )
    document_type: Mapped[DocumentType] = relationship(
        "DocumentType",
        back_populates="submitted_documents",
    )
    verification_runs: Mapped[list[VerificationRun]] = relationship(
        "VerificationRun",
        back_populates="submitted_document",
        cascade="all, delete-orphan",
    )

