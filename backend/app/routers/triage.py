from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.deps import get_db, get_actor_id, require_user
from app.schemas import TriageIn
from app.services.consent_service import require_consent
from app.services.triage_service import run_triage
from app.services.case_service import create_new_case
from app.services.audit_service import log_event

router = APIRouter(prefix="/api/v1", tags=["triage"])


@router.post("/triage")
def post_triage(payload: TriageIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    if payload.user_id != actor_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Forbidden")

    require_consent(db, actor_id, payload.case_id, payload.input_type)

    case_id = payload.case_id
    if not case_id:
        c = create_new_case(db, owner_id=actor_id, incident_type=None, language=payload.language)
        case_id = c.id
        db.commit()

    result = run_triage(
        db,
        user_id=actor_id,
        case_id=case_id,
        input_type=payload.input_type,
        text=payload.text or "",
        simulate_failure=payload.simulate_failure,
    )
    return result
