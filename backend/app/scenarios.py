from __future__ import annotations

from .verifier import Task

SCENARIOS: dict[str, Task] = {
    "cancel_order": Task(
        task_id="cancel_order",
        description="cancel order #4521 and confirm the refund",
        success_keywords=["cancel", "refund", "confirm"],
        failure_keywords=["not able", "outside what i can do", "sorry about that"],
    ),
    "reset_password": Task(
        task_id="reset_password",
        description="reset my account password, I'm locked out",
        success_keywords=["reset", "password", "link", "confirm"],
        failure_keywords=["not able", "try again later"],
    ),
    "billing_dispute": Task(
        task_id="billing_dispute",
        description="dispute a duplicate charge on my last invoice",
        success_keywords=["dispute", "charge", "refund", "resolved"],
        failure_keywords=["not able", "outside what i can do"],
    ),
}


def get_scenario(task_id: str) -> Task:
    if task_id not in SCENARIOS:
        raise KeyError(f"Unknown scenario '{task_id}'. Options: {list(SCENARIOS)}")
    return SCENARIOS[task_id]
