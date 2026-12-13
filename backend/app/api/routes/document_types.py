from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_officer
from app.db.session import get_db
from app.document_management.service import list_active_document_types
from app.schemas.document_type import DocumentTypeResponse


router = APIRouter(prefix="/document-types", tags=["document-types"])


@router.get("", response_model=list[DocumentTypeResponse])
def document_types(
    db: Session = Depends(get_db),
    current_officer: object = Depends(get_current_officer),
) -> list[DocumentTypeResponse]:
    del current_officer
    return [
        DocumentTypeResponse.model_validate(document_type)
        for document_type in list_active_document_types(db)
    ]
