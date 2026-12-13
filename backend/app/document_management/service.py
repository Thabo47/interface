from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document_type import DocumentType


def list_active_document_types(db: Session) -> list[DocumentType]:
    statement = (
        select(DocumentType)
        .where(DocumentType.is_active.is_(True))
        .order_by(DocumentType.code)
    )
    return list(db.scalars(statement))
