def test_confirmation_requirement(client):
    client.post("/api/v1/consent", headers={"X-Actor-Id": "user-1"},
                json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True})
    rc = client.post("/api/v1/cases", headers={"X-Actor-Id": "user-1"}, json={"owner_id": "user-1"})
    case_id = rc.json()["case_id"]
    # missing fields
    r = client.post(f"/api/v1/cases/{case_id}/confirm", headers={"X-Actor-Id": "user-1"},
                    json={"actor_id": "user-1", "confirmed": True, "amount": "", "transaction_reference": "", "occurred_at": ""})
    assert r.status_code == 400


def test_handoff_requires_export_consent(client):
    response = client.post(
        "/api/v1/cases",
        headers={"X-Actor-Id": "user-1"},
        json={"owner_id": "user-1"},
    )
    case_id = response.json()["case_id"]

    handoff = client.post(
        f"/api/v1/cases/{case_id}/handoff",
        headers={"X-Actor-Id": "user-1"},
        json={"actor_id": "user-1", "summary": "Prepared summary"},
    )

    assert handoff.status_code == 403
    assert "HANDOFF_EXPORT" in handoff.text


def test_triage_confirm_handoff_state_flow(client):
    client.post(
        "/api/v1/consent",
        headers={"X-Actor-Id": "user-1"},
        json={
            "user_id": "user-1",
            "purposes": ["TEXT_ANALYSIS", "HANDOFF_EXPORT"],
            "granted": True,
        },
    )
    triage = client.post(
        "/api/v1/triage",
        headers={"X-Actor-Id": "user-1"},
        json={"user_id": "user-1", "text": "hello"},
    ).json()
    case_id = triage["case_id"]

    confirm = client.post(
        f"/api/v1/cases/{case_id}/confirm",
        headers={"X-Actor-Id": "user-1"},
        json={
            "actor_id": "user-1",
            "confirmed": True,
            "amount": "100",
            "transaction_reference": "TXN1",
            "occurred_at": "2026-12-10T12:00:00Z",
        },
    )
    handoff = client.post(
        f"/api/v1/cases/{case_id}/handoff",
        headers={"X-Actor-Id": "user-1"},
        json={"actor_id": "user-1", "summary": "Prepared summary"},
    )

    assert confirm.status_code == 200
    assert confirm.json()["status"] == "RESCUE"
    assert handoff.status_code == 200
    assert handoff.json()["status"] == "HANDOFF_PREPARED"