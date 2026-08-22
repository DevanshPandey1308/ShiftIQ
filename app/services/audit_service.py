from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.utils.tabular import json_safe


def record_audit_event(
    db: Session,
    owner_id: int,
    action: str,
    resource_type: str,
    resource_id: int,
    details: dict | None = None,
) -> AuditLog:
    event = AuditLog(
        owner_id=owner_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=json_safe(details or {}),
    )
    db.add(event)
    db.commit()
    return event
