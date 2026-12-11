from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories.repo import get_case, list_review_queue, create_review_record, get_latest_triage_result
from app.state_machine import transition
from app.services.audit_service import log_event


def get_queue(db: Session, reviewer_id: str):
    # Any reviewer can view queue (demo). Return redacted rows.
    cases = list_review_queue(db)
    rows = []
    for c in cases:
        triage = get_latest_triage_result(db, c.id)
        rows.append({
            "case_id": c.id,
            "reason_codes": triage.reason_codes if triage else [],
            "age_hours": 0,  # simplified for demo
            "status": c.status,
            "risk_level": c.risk_level,
        })
    return rows


def submit_review(db: Session, reviewer_id: str, case_id: str, decision: str, note: str):
    c = get_case(db, case_id)
    if not c:
        raise HTTPException(status_code=404, detail="Case not found")
    rec = create_review_record(db, case_id=case_id, reviewer_id=reviewer_id, decision=decision, note=note)
    if c.status == "AWAITING_REVIEW":
        c.status = transition(c.status, "REVIEWED")
    c.assigned_reviewer_id = reviewer_id
    db.commit()
    log_event(db, reviewer_id, "REVIEW_SUBMITTED", case_id, {"decision": decision})
    return rec