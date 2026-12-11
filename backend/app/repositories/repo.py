from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import User, Case, Consent, Evidence, TriageResult, ReviewRecord, AuditEvent, SyncEvent


def get_user(db: Session, user_id: str) -> User | None:
    return db.get(User, user_id)


def create_case(db: Session, owner_id: str, incident_type: str | None, language: str) -> Case:
    c = Case(owner_id=owner_id, incident_type=incident_type, language=language, status="DRAFT")
    db.add(c)
    db.flush()
    return c


def get_case(db: Session, case_id: str) -> Case | None:
    return db.get(Case, case_id)


def get_latest_triage_result(db: Session, case_id: str) -> TriageResult | None:
    return db.scalars(
        select(TriageResult)
        .where(TriageResult.case_id == case_id)
        .order_by(TriageResult.created_at.desc())
    ).first()


def list_cases_for_user(db: Session, user_id: str):
    return db.scalars(select(Case).where(Case.owner_id == user_id).order_by(Case.created_at.desc())).all()


def update_case_fields(db: Session, case: Case):
    db.add(case)
    db.flush()
    return case


def create_consent(db: Session, user_id: str, case_id: str | None, purpose: str, granted: bool) -> Consent:
    c = Consent(user_id=user_id, case_id=case_id, purpose=purpose, granted=granted)
    db.add(c)
    db.flush()
    return c


def has_valid_consent(db: Session, user_id: str, case_id: str | None, purpose: str) -> bool:
    q = select(Consent).where(
        Consent.user_id == user_id,
        Consent.purpose == purpose,
        Consent.granted == True,  # noqa: E712
    )
    # If case_id provided, allow consent bound to that case OR global (case_id None)
    rows = db.scalars(q).all()
    for r in rows:
        if r.case_id is None or (case_id is not None and r.case_id == case_id):
            return True
    return False


def create_evidence(db: Session, case_id: str, file_type: str, sha256: str, captured_at: str, storage_reference: str) -> Evidence:
    e = Evidence(case_id=case_id, file_type=file_type, sha256=sha256, captured_at=captured_at, storage_reference=storage_reference)
    db.add(e)
    db.flush()
    return e


def create_triage_result(db: Session, case_id: str, verdict: str, risk_level: str, reason_codes: list,
                         rules_version: str, model_version: str, mode: str, confidence_band: str, extraction: dict) -> TriageResult:
    t = TriageResult(
        case_id=case_id,
        verdict=verdict,
        risk_level=risk_level,
        reason_codes=reason_codes,
        rules_version=rules_version,
        model_version=model_version,
        mode=mode,
        confidence_band=confidence_band,
        extraction=extraction,
    )
    db.add(t)
    db.flush()
    return t


def list_review_queue(db: Session):
    return db.scalars(select(Case).where(Case.status.in_(["AWAITING_REVIEW", "TRIAGED", "REVIEWED"])).order_by(Case.created_at.asc())).all()


def create_review_record(db: Session, case_id: str, reviewer_id: str, decision: str, note: str) -> ReviewRecord:
    r = ReviewRecord(case_id=case_id, reviewer_id=reviewer_id, decision=decision, note=note)
    db.add(r)
    db.flush()
    return r


def create_audit_event(db: Session, actor_id: str, event_type: str, case_id: str | None, metadata: dict) -> AuditEvent:
    a = AuditEvent(actor_id=actor_id, event_type=event_type, case_id=case_id, meta=metadata or {})
    db.add(a)
    db.flush()
    return a


def list_audit_events(db: Session, case_id: str):
    return db.scalars(select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.created_at.asc())).all()


def get_sync_by_key(db: Session, idempotency_key: str) -> SyncEvent | None:
    return db.scalars(select(SyncEvent).where(SyncEvent.idempotency_key == idempotency_key)).first()


def create_sync_event(db: Session, idempotency_key: str, actor_id: str, event_type: str, payload: dict) -> SyncEvent:
    s = SyncEvent(idempotency_key=idempotency_key, actor_id=actor_id, event_type=event_type, payload=payload)
    db.add(s)
    db.flush()
    return s