from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Boolean, CheckConstraint, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.submitted_document import SubmittedDocument


class DocumentType(TimestampMixin, Base):
    __tablename__ = "document_types"
    __table_args__ = (
        CheckConstraint("length(code) > 0", name="ck_document_types_code_not_empty"),
        CheckConstraint(
            "category IN ('driver_license', 'vehicle_license_disc', "
            "'public_transport_permit')",
            name="ck_document_types_category",
        ),
        CheckConstraint(
            "permit_class IS NULL OR permit_class IN ('A', 'B', 'C', 'D')",
            name="ck_document_types_permit_class",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    category: Mapped[str] = mapped_column(String(64), index=True)
    permit_class: Mapped[str | None] = mapped_column(String(1))
    display_name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(String(512))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    field_profile_version: Mapped[str] = mapped_column(String(64), default="unconfigured")
    rule_profile_version: Mapped[str] = mapped_column(String(64), default="unconfigured")

    submitted_documents: Mapped[list[SubmittedDocument]] = relationship(
        "SubmittedDocument",
        back_populates="document_type",
    )

