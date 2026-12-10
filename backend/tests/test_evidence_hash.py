import io


def test_evidence_hash_reproducible(client):
    # create case
    client.post("/api/v1/consent", headers={"X-Actor-Id": "user-1"},
                json={"user_id": "user-1", "case_id": None, "purposes": ["TEXT_ANALYSIS"], "granted": True})
    rc = client.post("/api/v1/cases", headers={"X-Actor-Id": "user-1"}, json={"owner_id": "user-1"})
    case_id = rc.json()["case_id"]
    content = b"hello evidence bytes"
    files = {"file": ("note.txt", io.BytesIO(content), "text/plain")}
    data = {"captured_at": "2026-12-10T12:00:00Z"}
    r1 = client.post(f"/api/v1/cases/{case_id}/evidence", headers={"X-Actor-Id": "user-1"}, files=files, data=data)
    assert r1.status_code == 200
    h1 = r1.json()["sha256"]
    # same bytes -> same hash
    import hashlib
    assert h1 == hashlib.sha256(content).hexdigest()