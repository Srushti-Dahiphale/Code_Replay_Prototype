from sqlalchemy.orm import Session
from app.repositories.repo import create_audit_event, list_audit_events


def log_event(
    db: Session,
    actor_id: str,
    event_type: str,
    case_id: str | None,
    metadata: dict | None = None,
    commit: bool = True,
):
    create_audit_event(db, actor_id=actor_id, event_type=event_type, case_id=case_id, metadata=metadata or {})
    if commit:
        db.commit()
    else:
        db.flush()


def get_audit(db: Session, case_id: str):
    return list_audit_events(db, case_id)