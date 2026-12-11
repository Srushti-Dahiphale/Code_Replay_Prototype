def test_consent_gate_blocks_without_consent(client):
    # No consent recorded -> triage should be forbidden
    r = client.post(
        "/api/v1/triage",
        headers={"X-Actor-Id": "user-1"},
        json={"user_id": "user-1", "input_type": "text", "text": "hello", "simulate_failure": False},
    )
    assert r.status_code == 403
    assert "consent" in r.text.lower() or "Missing required consent" in r.text


def test_sync_triage_requires_text_consent(client):
    response = client.post(
        "/api/v1/sync",
        headers={"X-Actor-Id": "user-1"},
        json={
            "actor_id": "user-1",
            "events": [{
                "idempotency_key": "triage-without-consent",
                "event_type": "create_case_with_triage",
                "payload": {"text": "suspicious message"},
            }],
        },
    )

    assert response.status_code == 403
    assert "TEXT_ANALYSIS" in response.text