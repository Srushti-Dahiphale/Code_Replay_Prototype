def test_bounded_retry_fallback_labels_limited_analysis(client):
    client.post("/api/v1/consent", headers={"X-Actor-Id": "user-1"},
                json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True})
    r = client.post("/api/v1/triage", headers={"X-Actor-Id": "user-1"},
                    json={"user_id": "user-1", "input_type": "text", "text": "suspicious message", "simulate_failure": True})
    assert r.status_code == 200
    assert r.json()["mode"] == "LIMITED ANALYSIS"
    assert r.json()["model_version"] == "heuristic-fallback"