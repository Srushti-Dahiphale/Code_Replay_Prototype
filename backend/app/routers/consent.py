from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.deps import get_db, get_actor_id, require_user
from app.schemas import ConsentIn
from app.services.consent_service import record_consent
from app.services.audit_service import log_event

router = APIRouter(prefix="/api/v1", tags=["consent"])


@router.post("/consent")
def post_consent(payload: ConsentIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    if payload.user_id != actor_id:
        # server-side authorization: actor can only record consent for self
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Forbidden: user_id must match actor")
    res = record_consent(
        db,
        user_id=payload.user_id,
        case_id=payload.case_id,
        purposes=payload.purposes,
        granted=payload.granted,
        incident_reported=payload.incident_reported,
    )
    log_event(db, actor_id, "CONSENT_RECORDED" if payload.granted else "CONSENT_DENIED", payload.case_id, {"purposes": payload.purposes})
    db.commit()
    return res