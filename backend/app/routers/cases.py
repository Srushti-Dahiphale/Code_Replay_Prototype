from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.deps import get_db, get_actor_id, require_user
from app.schemas import CaseCreateIn, CasePatchIn, ConfirmIn, HandoffIn
from app.services.case_service import create_new_case, patch_case, confirm_case, prepare_handoff, list_my_cases
from app.services.evidence_service import add_evidence
from app.repositories.repo import get_case, get_latest_triage_result
from app.policy.verdict_policy import RECOMMENDED_ACTIONS
from fastapi import HTTPException

router = APIRouter(prefix="/api/v1", tags=["cases"])


@router.post("/cases")
def post_case(payload: CaseCreateIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    if payload.owner_id != actor_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    c = create_new_case(db, owner_id=actor_id, incident_type=payload.incident_type, language=payload.language)
    return {"case_id": c.id, "status": c.status}


@router.get("/cases")
def get_cases(db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    cases = list_my_cases(db, actor_id)
    return [
        {
            "case_id": c.id,
            "status": c.status,
            "last_verdict": c.last_verdict,
            "risk_level": c.risk_level,
            "review_required": c.review_required,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in cases
    ]


@router.get("/cases/{case_id}")
def get_case_detail(case_id: str, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    actor = require_user(db, actor_id)
    c = get_case(db, case_id)
    if not c:
        raise HTTPException(status_code=404, detail="Case not found")
    if c.owner_id != actor_id and actor.role != "reviewer":
        raise HTTPException(status_code=403, detail="Forbidden")
    triage = get_latest_triage_result(db, c.id)
    return {
        "case_id": c.id,
        "owner_id": c.owner_id,
        "status": c.status,
        "incident_type": c.incident_type,
        "language": c.language,
        "redacted_excerpt": c.redacted_excerpt,
        "last_verdict": c.last_verdict,
        "risk_level": c.risk_level,
        "review_required": c.review_required,
        "amount": c.amount,
        "transaction_reference": c.transaction_reference,
        "occurred_at": c.occurred_at,
        "confirmed_at": c.confirmed_at.isoformat() if c.confirmed_at else None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "updated_at": c.updated_at.isoformat() if c.updated_at else None,
        "triage": {
            "reason_codes": triage.reason_codes,
            "rules_version": triage.rules_version,
            "model_version": triage.model_version,
            "mode": triage.mode,
            "confidence_band": triage.confidence_band,
            "recommended_action": RECOMMENDED_ACTIONS[triage.verdict],
        } if triage else None,
    }


@router.patch("/cases/{case_id}")
def patch_case_route(case_id: str, payload: CasePatchIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    c = patch_case(db, actor_id, case_id, payload.model_dump(exclude_none=True))
    return {"case_id": c.id, "status": c.status}


@router.post("/cases/{case_id}/evidence")
async def post_evidence(
    case_id: str,
    file: UploadFile = File(...),
    captured_at: str = Form(...),
    db: Session = Depends(get_db),
    actor_id: str = Depends(get_actor_id),
):
    require_user(db, actor_id)
    content = await file.read(2 * 1024 * 1024 + 1)
    res = add_evidence(db, actor_id, case_id, content, file.content_type or "application/octet-stream", captured_at)
    return res


@router.post("/cases/{case_id}/confirm")
def post_confirm(case_id: str, payload: ConfirmIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    if payload.actor_id != actor_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    c = confirm_case(db, actor_id, case_id, payload.confirmed, payload.amount, payload.transaction_reference, payload.occurred_at)
    return {"case_id": c.id, "status": c.status, "confirmed_at": c.confirmed_at.isoformat() if c.confirmed_at else None}


@router.post("/cases/{case_id}/handoff")
def post_handoff(case_id: str, payload: HandoffIn, db: Session = Depends(get_db), actor_id: str = Depends(get_actor_id)):
    require_user(db, actor_id)
    if payload.actor_id != actor_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return prepare_handoff(db, actor_id, case_id, payload.summary)