def test_high_risk_cannot_be_no_known_pattern(client):
    client.post("/api/v1/consent", headers={"X-Actor-Id": "user-1"},
                json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True})
    r = client.post("/api/v1/triage", headers={"X-Actor-Id": "user-1"},
                    json={"user_id": "user-1", "input_type": "text", "text": "Please install APK and share OTP", "simulate_failure": False})
    assert r.status_code == 200
    assert r.json()["verdict"] != "NO_KNOWN_PATTERN"
    assert r.json()["verdict"] == "LIKELY_SCAM"