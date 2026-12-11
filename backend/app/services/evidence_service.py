import hashlib
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories.repo import create_evidence, get_case
from app.services.audit_service import log_event
from app.services.consent_service import require_purpose_consent


MAX_EVIDENCE_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_MIME = {"image/png", "image/jpeg", "image/webp", "text/plain"}


def add_evidence(db: Session, actor_id: str, case_id: str, file_bytes: bytes, file_type: str, captured_at: str):
    case = get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    if case.owner_id != actor_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    require_purpose_consent(db, actor_id, case_id, "EVIDENCE_STORAGE")
    if file_type not in ALLOWED_MIME:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    if len(file_bytes) > MAX_EVIDENCE_BYTES:
        raise HTTPException(status_code=400, detail="File too large")

    sha = hashlib.sha256(file_bytes).hexdigest()
    storage_ref = f"inline://{sha}"  # prototype: store hash ref only
    ev = create_evidence(db, case_id=case_id, file_type=file_type, sha256=sha, captured_at=captured_at, storage_reference=storage_ref)
    db.commit()
    log_event(db, actor_id, "EVIDENCE_ADDED", case_id, {"evidence_id": ev.id, "sha256": sha, "file_type": file_type})
    return {"evidence_id": ev.id, "sha256": sha, "captured_at": captured_at, "file_type": file_type}

