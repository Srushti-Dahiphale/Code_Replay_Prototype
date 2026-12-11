def _grant_text_consent(client):
    client.post(
        "/api/v1/consent",
        headers={"X-Actor-Id": "user-1"},
        json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True, "incident_reported": False},
    )


def test_three_verdicts_only(client):
    _grant_text_consent(client)
    # LIKELY_SCAM
    r1 = client.post("/api/v1/triage", headers={"X-Actor-Id": "user-1"},
                     json={"user_id": "user-1", "input_type": "text", "text": "Share OTP and PIN now", "simulate_failure": False})
    assert r1.status_code == 200
    assert r1.json()["verdict"] in {"LIKELY_SCAM", "UNCLEAR", "NO_KNOWN_PATTERN"}
    assert r1.json()["verdict"] != "SAFE"
    case = client.get(
        f"/api/v1/cases/{r1.json()['case_id']}",
        headers={"X-Actor-Id": "user-1"},
    )
    assert case.json()["triage"]["mode"] == r1.json()["mode"]
    assert case.json()["triage"]["recommended_action"] == r1.json()["recommended_action"]
    queue = client.get("/api/v1/review/queue", headers={"X-Actor-Id": "reviewer-1"})
    queued_case = next(row for row in queue.json() if row["case_id"] == r1.json()["case_id"])
    assert "ASKS_FOR_OTP" in queued_case["reason_codes"]