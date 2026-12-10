def test_confirmation_requirement(client):
    client.post("/api/v1/consent", headers={"X-Actor-Id": "user-1"},
                json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True})
    rc = client.post("/api/v1/cases", headers={"X-Actor-Id": "user-1"}, json={"owner_id": "user-1"})
    case_id = rc.json()["case_id"]
    # missing fields
    r = client.post(f"/api/v1/cases/{case_id}/confirm", headers={"X-Actor-Id": "user-1"},
                    json={"actor_id": "user-1", "confirmed": True, "amount": "", "transaction_reference": "", "occurred_at": ""})
    assert r.status_code == 400