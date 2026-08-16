"""
Target Agent
============
This is the agent being STRESS-TESTED by the simulation -- swap in whatever
you want to evaluate (a real LLM call, a customer-support bot, etc).

`mock_agent_reply` is a deliberately imperfect scripted agent used for demos
and tests: it answers correctly ~70% of the time and gives a weak/deflecting
answer the rest of the time, so you can actually observe trait alphas
escalate and de-escalate across a conversation.
"""
from __future__ import annotations

import random


def mock_agent_reply(task_description: str, user_message: str, turn: int) -> str:
    """A scripted stand-in agent with a realistic failure rate (~30%)."""
    good_replies = [
        f"Done -- I've processed that: {task_description}. Is there anything else?",
        f"Confirmed. {task_description} has been completed successfully.",
        f"I've resolved this: {task_description}. You should see the update now.",
    ]
    weak_replies = [
        "I'm not able to help with that right now, maybe try again later.",
        "Could you clarify what you mean? I'm not sure I follow.",
        "That's outside what I can do, sorry about that.",
    ]

    # first turn is always a decent acknowledgement; afterwards it's ~70% good
    if turn == 0:
        return random.choice(good_replies)
    return random.choice(good_replies) if random.random() < 0.7 else random.choice(weak_replies)


async def llm_agent_reply(task_description: str, user_message: str, history: list[dict]) -> str:
    """
    Production path: call the real agent under test (your own product's
    agent, or any LLM API). Left as a stub -- this is the integration point
    a real SimLab-style harness would plug an arbitrary agent into.
    """
    raise NotImplementedError("Wire this up to the agent you want to stress-test.")
