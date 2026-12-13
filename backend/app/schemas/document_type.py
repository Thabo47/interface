from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DocumentTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    code: str
    category: str
    permit_class: str | None
    display_name: str
    description: str | None
    is_active: bool

