def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_list_scenarios(client):
    resp = client.get("/scenarios")
    assert resp.status_code == 200
    body = resp.json()
    assert "cancel_order" in body


def test_start_conversation_unknown_task_returns_404(client):
    resp = client.post("/conversations", json={"task_id": "does_not_exist"})
    assert resp.status_code == 404


def test_start_conversation_returns_running_then_completes(client):
    # celery runs eagerly in tests, so by the time this call returns the
    # simulation has already fully executed
    resp = client.post("/conversations", json={"task_id": "cancel_order"})
    assert resp.status_code == 202
    body = resp.json()
    conversation_id = body["conversation_id"]

    detail = client.get(f"/conversations/{conversation_id}")
    assert detail.status_code == 200
    data = detail.json()
    assert data["status"] in {"success", "failed"}
    assert len(data["turns"]) >= 1
    # every turn should carry a full trait snapshot for the trajectory chart
    for turn in data["turns"]:
        assert set(turn["trait_alphas"].keys()) == {
            "impatience", "skepticism", "confusion", "incoherence"
        }


def test_get_missing_conversation_404s(client):
    resp = client.get("/conversations/does-not-exist")
    assert resp.status_code == 404


def test_list_conversations_returns_recent_first(client):
    client.post("/conversations", json={"task_id": "reset_password"})
    client.post("/conversations", json={"task_id": "billing_dispute"})

    resp = client.get("/conversations")
    assert resp.status_code == 200
    rows = resp.json()
    assert len(rows) >= 2
    # newest created_at should come first
    timestamps = [r["created_at"] for r in rows]
    assert timestamps == sorted(timestamps, reverse=True)
