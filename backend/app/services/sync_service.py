from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.repositories.repo import get_sync_by_key, create_sync_event
from app.services.case_service import create_new_case
from app.services.triage_service import prepare_triage, run_triage
from app.services.audit_service import log_event
from app.services.consent_service import require_consent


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
        if etype not in {"create_case", "create_case_with_triage"}:
            raise HTTPException(status_code=400, detail=f"Unknown event_type: {etype}")

        prepared = None
        input_type = payload.get("input_type", "text")
        if etype == "create_case_with_triage":
            if input_type not in {"text", "screenshot", "voice"}:
                raise HTTPException(status_code=400, detail="Invalid input_type")
            require_consent(db, actor_id, None, input_type)
            db.rollback()
            prepared = prepare_triage(payload.get("text", ""), simulate_failure=False)

        try:
            sync_event = create_sync_event(
                db,
                idempotency_key=ikey,
                actor_id=actor_id,
                event_type=etype,
                payload={},
            )
            db.flush()
            c = create_new_case(
                db,
                owner_id=actor_id,
                incident_type=payload.get("incident_type"),
                language=payload.get("language", "en"),
                commit=False,
            )
            if etype == "create_case_with_triage":
                run_triage(
                    db,
                    user_id=actor_id,
                    case_id=c.id,
                    input_type=input_type,
                    text=payload.get("text", ""),
                    simulate_failure=False,
                    commit=False,
                    prepared=prepared,
                )
            sync_event.payload = {"case_id": c.id}
            log_event(
                db,
                actor_id,
                "SYNC_EVENT_ACCEPTED",
                None,
                {"idempotency_key": ikey, "event_type": etype},
                commit=False,
            )
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            if get_sync_by_key(db, ikey):
                results.append({"idempotency_key": ikey, "status": "duplicate_ignored"})
                continue
            raise
        except Exception:
            db.rollback()
            raise
        results.append({"idempotency_key": ikey, "status": "accepted", "case_id": c.id})
    return {"results": results}