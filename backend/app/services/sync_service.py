from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories.repo import get_sync_by_key, create_sync_event
from app.services.case_service import create_new_case
from app.services.triage_service import run_triage
from app.services.audit_service import log_event


def process_sync(db: Session, actor_id: str, events: list[dict]):
    results = []
    for ev in events:
        ikey = ev["idempotency_key"]
        existing = get_sync_by_key(db, ikey)
        if existing:
            results.append({"idempotency_key": ikey, "status": "duplicate_ignored"})
            continue
        etype = ev["event_type"]
        payload = ev.get("payload", {})
        if etype == "create_case":
            c = create_new_case(db, owner_id=actor_id, incident_type=payload.get("incident_type"), language=payload.get("language", "en"))
            create_sync_event(db, idempotency_key=ikey, actor_id=actor_id, event_type=etype, payload={"case_id": c.id})
            db.commit()
            results.append({"idempotency_key": ikey, "status": "accepted", "case_id": c.id})
        elif etype == "create_case_with_triage":
            c = create_new_case(db, owner_id=actor_id, incident_type=payload.get("incident_type"), language=payload.get("language", "en"))
            # minimal triage
            run_triage(db, user_id=actor_id, case_id=c.id, input_type="text", text=payload.get("text", ""), simulate_failure=False)
            create_sync_event(db, idempotency_key=ikey, actor_id=actor_id, event_type=etype, payload={"case_id": c.id})
            db.commit()
            results.append({"idempotency_key": ikey, "status": "accepted", "case_id": c.id})
        else:
            raise HTTPException(status_code=400, detail=f"Unknown event_type: {etype}")
        log_event(db, actor_id, "SYNC_EVENT_ACCEPTED", None, {"idempotency_key": ikey, "event_type": etype})
    return {"results": results}