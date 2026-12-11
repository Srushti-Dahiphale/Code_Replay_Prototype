from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories.repo import create_case, get_case, list_cases_for_user, update_case_fields
from app.state_machine import transition
from app.services.audit_service import log_event
from app.services.consent_service import require_purpose_consent


def create_new_case(db: Session, owner_id: str, incident_type: str | None, language: str, commit: bool = True):
    c = create_case(db, owner_id=owner_id, incident_type=incident_type, language=language)
    if commit:
        db.commit()
    log_event(db, owner_id, "CASE_CREATED", c.id, {"incident_type": incident_type}, commit=commit)
    return c


def get_case_for_actor(db: Session, actor_id: str, case_id: str):
    c = get_case(db, case_id)
    if not c:
        raise HTTPException(status_code=404, detail="Case not found")
    if c.owner_id != actor_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return c


def patch_case(db: Session, actor_id: str, case_id: str, patch: dict):
    c = get_case_for_actor(db, actor_id, case_id)
    # Allow status transitions via patch.status if provided
    if "status" in patch and patch["status"]:
        new_status = patch.pop("status")
        try:
            c.status = transition(c.status, new_status)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    for k, v in patch.items():
        if hasattr(c, k) and v is not None:
            setattr(c, k, v)
    db.commit()
    log_event(db, actor_id, "CASE_UPDATED", case_id, {"fields": list(patch.keys())})
    return c


def confirm_case(db: Session, actor_id: str, case_id: str, confirmed: bool, amount: str, transaction_reference: str, occurred_at: str):
    c = get_case_for_actor(db, actor_id, case_id)
    if not confirmed:
        raise HTTPException(status_code=400, detail="Confirmation required")
    if not amount or not transaction_reference or not occurred_at:
        raise HTTPException(status_code=400, detail="amount, transaction_reference, occurred_at are required")
    c.amount = amount
    c.transaction_reference = transaction_reference
    c.occurred_at = occurred_at
    from datetime import datetime, timezone
    c.confirmed_at = datetime.now(timezone.utc)
    # Move to RESCUE if coming from TRIAGED/REVIEWED
    if c.status in ("TRIAGED", "REVIEWED", "AWAITING_REVIEW"):
        c.status = transition(c.status, "RESCUE")
    db.commit()
    log_event(db, actor_id, "CASE_CONFIRMED", case_id, {"amount": amount, "transaction_reference": transaction_reference})
    return c


def prepare_handoff(db: Session, actor_id: str, case_id: str, summary: str):
    c = get_case_for_actor(db, actor_id, case_id)
    require_purpose_consent(db, actor_id, case_id, "HANDOFF_EXPORT")
    if c.status not in ("RESCUE", "HANDOFF_PREPARED"):
        # allow if has confirmed fields
        if not (c.amount and c.transaction_reference and c.occurred_at):
            raise HTTPException(status_code=400, detail="Confirm critical fields before handoff")
    c.status = transition(c.status, "HANDOFF_PREPARED")
    db.commit()
    log_event(db, actor_id, "HANDOFF_PREPARED", case_id, {"summary_len": len(summary or "")})
    return {"case_id": c.id, "status": c.status, "summary": summary, "banner": "PREPARED — NOT SUBMITTED"}


def list_my_cases(db: Session, actor_id: str):
    return list_cases_for_user(db, actor_id)