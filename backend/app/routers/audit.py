from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.deps import get_db, get_actor_id, require_user
from app.services.audit_service import get_audit
from app.repositories.repo import get_case

router = APIRouter(prefix="/api/v1", tags=["audit"])


@router.get("/cases/{case_id}/audit")
def case_audit(case_id: str, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    u = require_user(db, actor_id)
    c = get_case(db, case_id)
    if not c:
        raise HTTPException(status_code=404, detail="Case not found")
    # Allow owner or reviewer to read audit
    if c.owner_id != actor_id and u.role != "reviewer":
        raise HTTPException(status_code=403, detail="Forbidden")
    events = get_audit(db, case_id)
    return [
        {
            "id": e.id,
            "actor_id": e.actor_id,
            "event_type": e.event_type,
            "metadata": e.meta,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in events
    ]