import json
from hashlib import sha256
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent


def record_audit_event(
    db: Session,
    *,
    officer_id: UUID | None,
    action: str,
    entity_type: str,
    entity_id: str | None,
    correlation_id: UUID | None,
    details: dict[str, object] | None,
) -> AuditEvent:
    canonical = json.dumps(
        {
            "officer_id": str(officer_id) if officer_id else None,
            "action": action,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "correlation_id": str(correlation_id) if correlation_id else None,
            "details": details,
        },
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    event = AuditEvent(
        officer_id=officer_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        correlation_id=correlation_id,
        details=details,
        event_hash=sha256(canonical.encode("utf-8")).hexdigest(),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

