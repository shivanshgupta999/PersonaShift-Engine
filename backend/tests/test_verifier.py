from app.verifier import Task, heuristic_quality, is_task_complete

TASK = Task(
    task_id="cancel_order",
    description="cancel order #4521 and confirm the refund",
    success_keywords=["cancel", "refund", "confirm"],
    failure_keywords=["not able", "outside what i can do"],
)


def test_full_success_reply_scores_high():
    reply = "Confirmed -- I've cancelled order #4521 and issued the refund."
    assert heuristic_quality(TASK, reply) >= 0.75
    assert is_task_complete(TASK, reply)


def test_failure_keywords_score_low():
    reply = "I'm not able to help with that right now."
    assert heuristic_quality(TASK, reply) <= 0.3
    assert not is_task_complete(TASK, reply)


def test_vague_reply_scores_moderate_not_high():
    reply = "Let me look into that for you."
    score = heuristic_quality(TASK, reply)
    assert 0.2 <= score < 0.75


def test_hedging_reduces_score():
    hedging = "I think maybe the order is cancelled, not sure about the refund."
    confident = "The order is cancelled and the refund is confirmed."
    assert heuristic_quality(TASK, hedging) < heuristic_quality(TASK, confident)
