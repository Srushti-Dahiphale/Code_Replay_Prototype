import pytest

from app.models import Case
from app.repositories.repo import create_consent, get_sync_by_key
from app.services.sync_service import process_sync


def test_failed_sync_rolls_back_case_and_idempotency_key(db_session, monkeypatch):
    create_consent(db_session, "user-1", None, "TEXT_ANALYSIS", True)
    db_session.commit()

    def fail_triage(*args, **kwargs):
        raise RuntimeError("simulated triage failure")

    monkeypatch.setattr("app.services.sync_service.run_triage", fail_triage)

    with pytest.raises(RuntimeError, match="simulated triage failure"):
        process_sync(
            db_session,
            "user-1",
            [{
                "idempotency_key": "failed-sync",
                "event_type": "create_case_with_triage",
                "payload": {"input_type": "text", "text": "suspicious message"},
            }],
        )

    assert db_session.query(Case).count() == 0
    assert get_sync_by_key(db_session, "failed-sync") is None
