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
