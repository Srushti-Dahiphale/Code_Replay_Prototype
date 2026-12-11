from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.repositories.repo import create_consent, has_valid_consent


REQUIRED_PURPOSES_BY_INPUT = {
    "text": {"TEXT_ANALYSIS"},
    "screenshot": {"SCREENSHOT_ANALYSIS"},
    "voice": {"VOICE_ANALYSIS"},
}


def record_consent(db: Session, user_id: str, case_id: str | None, purposes: list[str], granted: bool, incident_reported: bool):
    if not granted:
        # Denied: persist nothing per spec? "Denied consent returns ... and persists nothing."
        return {"ok": False, "message": "Consent denied. No processing, no evidence retained."}
    for p in purposes:
        create_consent(db, user_id=user_id, case_id=case_id, purpose=p, granted=True)
    if incident_reported:
        create_consent(db, user_id=user_id, case_id=case_id, purpose="INCIDENT_REPORTED", granted=True)
    db.commit()
    return {"ok": True, "message": "Consent recorded."}


def require_consent(db: Session, user_id: str, case_id: str | None, input_type: str):
    required = REQUIRED_PURPOSES_BY_INPUT.get(input_type, {"TEXT_ANALYSIS"})
    for p in required:
        require_purpose_consent(db, user_id, case_id, p)


def require_purpose_consent(db: Session, user_id: str, case_id: str | None, purpose: str):
    if not has_valid_consent(db, user_id, case_id, purpose):
        raise HTTPException(status_code=403, detail=f"Missing required consent: {purpose}")