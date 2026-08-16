"""
Verifier
========
Scores an agent's reply against the task's goal state and the user's last
message. Returns a float in [0, 1]:
  1.0 -> reply fully resolves / correctly addresses the user's request
  0.0 -> reply is wrong, unhelpful, or ignores the request

This is deliberately pluggable: `heuristic_quality` is a fast, dependency-free
scorer used in unit tests and CI. `llm_quality` (stubbed) shows where you'd
swap in an LLM-as-judge call in production, matching how Collinear's own
verifier primitives are described in their SimLab docs.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Task:
    """A single scenario the simulated user is trying to accomplish."""
    task_id: str
    description: str
    # keywords whose presence in the agent's reply count as "addressing" the ask
    success_keywords: list[str]
    # keywords that indicate the agent got it wrong / refused / deflected
    failure_keywords: list[str]


def heuristic_quality(task: Task, agent_reply: str) -> float:
    """Cheap, deterministic, no external calls -- good for unit tests & CI."""
    text = agent_reply.lower()

    hits = sum(1 for kw in task.success_keywords if kw.lower() in text)
    misses = sum(1 for kw in task.failure_keywords if kw.lower() in text)

    if misses > 0:
        return max(0.0, 0.3 - 0.1 * misses)

    if hits == 0:
        return 0.35  # vague / non-committal reply

    coverage = hits / max(1, len(task.success_keywords))
    # reward decisive, specific replies over hedging ones
    hedging = bool(re.search(r"\b(maybe|i think|not sure|possibly)\b", text))
    score = 0.4 + 0.6 * coverage
    if hedging:
        score *= 0.85
    return round(min(1.0, score), 3)


def is_task_complete(task: Task, agent_reply: str, threshold: float = 0.75) -> bool:
    return heuristic_quality(task, agent_reply) >= threshold


async def llm_quality(task: Task, agent_reply: str, user_message: str) -> float:
    """
    Production path: call an LLM-as-judge with a rubric, mirroring how
    Together Evals / Collinear score simulation trajectories. Left as a
    documented stub so the swap-in point is obvious; heuristic_quality is
    what tests and the default docker-compose stack actually exercise.
    """
    raise NotImplementedError(
        "Wire this up to your LLM provider of choice (see backend/app/agent.py "
        "for the same pattern used for the target agent)."
    )
