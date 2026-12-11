from types import SimpleNamespace

from sqlalchemy.exc import IntegrityError

from app.services.sync_service import process_sync


def test_sync_idempotency(client):
    payload = {
        "actor_id": "user-1",
        "events": [{"idempotency_key": "k1", "event_type": "create_case", "payload": {"incident_type": "UPI_FRAUD", "language": "en"}}],
    }
    r1 = client.post("/api/v1/sync", headers={"X-Actor-Id": "user-1"}, json=payload)
    assert r1.status_code == 200
    r2 = client.post("/api/v1/sync", headers={"X-Actor-Id": "user-1"}, json=payload)
    assert r2.status_code == 200
    assert r2.json()["results"][0]["status"] == "duplicate_ignored"


def test_sync_triage_accepts_screenshot_consent(client):
    client.post(
        "/api/v1/consent",
        headers={"X-Actor-Id": "user-1"},
        json={
            "user_id": "user-1",
            "purposes": ["SCREENSHOT_ANALYSIS"],
            "granted": True,
        },
    )
    response = client.post(
        "/api/v1/sync",
        headers={"X-Actor-Id": "user-1"},
        json={
            "actor_id": "user-1",
            "events": [{
                "idempotency_key": "screenshot-sync",
                "event_type": "create_case_with_triage",
                "payload": {"input_type": "screenshot", "text": "suspicious text"},
            }],
        },
    )

    assert response.status_code == 200
    assert response.json()["results"][0]["status"] == "accepted"


def test_sync_unique_key_race_is_treated_as_duplicate(db_session, monkeypatch):
    calls = 0

    def find_sync(db, key):
        nonlocal calls
        calls += 1
        if calls == 1:
            return None
        return SimpleNamespace(idempotency_key=key)

    def conflict(*args, **kwargs):
        raise IntegrityError("insert", {}, Exception("duplicate key"))

    monkeypatch.setattr("app.services.sync_service.get_sync_by_key", find_sync)
    monkeypatch.setattr("app.services.sync_service.create_sync_event", conflict)

    result = process_sync(
        db_session,
        "user-1",
        [{
            "idempotency_key": "concurrent-sync",
            "event_type": "create_case",
            "payload": {},
        }],
    )

    assert result["results"][0]["status"] == "duplicate_ignored"
