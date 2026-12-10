def test_consent_gate_blocks_without_consent(client):
    # No consent recorded -> triage should be forbidden
    r = client.post(
        "/api/v1/triage",
        headers={"X-Actor-Id": "user-1"},
        json={"user_id": "user-1", "input_type": "text", "text": "hello", "simulate_failure": False},
    )
    assert r.status_code == 403
    assert "consent" in r.text.lower() or "Missing required consent" in r.text