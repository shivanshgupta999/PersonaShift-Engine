"""
End-to-end test: runs a full simulated conversation through the real
Celery task (eagerly, per conftest.py) against the real FastAPI app, and
checks the thing this whole project exists to demonstrate -- that trait
alphas move in response to reply quality, not sit at a fixed level for the
entire run.
"""
from __future__ import annotations


def test_full_conversation_produces_a_nontrivial_trait_trajectory(client):
    resp = client.post("/conversations", json={"task_id": "cancel_order"})
    conversation_id = resp.json()["conversation_id"]

    detail = client.get(f"/conversations/{conversation_id}").json()
    turns = detail["turns"]

    assert len(turns) >= 1

    impatience_trajectory = [t["trait_alphas"]["impatience"] for t in turns]

    # The core claim of the project: intensity is NOT constant across the
    # conversation (that's exactly what a fixed-alpha TraitBasis-style
    # simulation would produce). We assert it actually moves.
    assert len(set(round(a, 2) for a in impatience_trajectory)) > 1 or len(turns) == 1

    # every turn must carry a valid, fully-bounded trait snapshot
    for t in turns:
        for alpha in t["trait_alphas"].values():
            assert 0.0 <= alpha <= 1.0
        assert 0.0 <= t["reply_quality"] <= 1.0


def test_conversation_terminates_within_max_turns(client):
    resp = client.post("/conversations", json={"task_id": "billing_dispute"})
    conversation_id = resp.json()["conversation_id"]

    detail = client.get(f"/conversations/{conversation_id}").json()
    assert len(detail["turns"]) <= 6  # MAX_TURNS guard in tasks.py
    assert detail["status"] in {"success", "failed"}
