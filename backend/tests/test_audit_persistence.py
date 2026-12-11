def test_case_creation_audit_event_is_persisted(client):
    response = client.post(
        "/api/v1/cases",
        headers={"X-Actor-Id": "user-1"},
        json={"owner_id": "user-1"},
    )
    case_id = response.json()["case_id"]

    audit = client.get(
        f"/api/v1/cases/{case_id}/audit",
        headers={"X-Actor-Id": "user-1"},
    )

    assert audit.status_code == 200
    assert any(event["event_type"] == "CASE_CREATED" for event in audit.json())
