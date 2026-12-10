def test_cross_case_denial(client):
    # user-1 creates case
    client.post("/api/v1/consent", headers={"X-Actor-Id": "user-1"},
                json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True})
    r = client.post("/api/v1/cases", headers={"X-Actor-Id": "user-1"}, json={"owner_id": "user-1", "language": "en"})
    case_id = r.json()["case_id"]
    # user-2 tries to access
    r2 = client.get(f"/api/v1/cases/{case_id}", headers={"X-Actor-Id": "user-2"})
    assert r2.status_code in (403, 404)