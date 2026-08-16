"""
Simulated User
==============
Generates the next user message given the task, the conversation so far,
and the CURRENT (dynamic) trait state -- as opposed to Collinear's TraitBasis,
where the trait intensity is fixed for the whole conversation.

Two backends:
  - `template_user_message`: deterministic, keyword-based phrasing. Used in
    tests/CI so runs are 100% reproducible without an LLM call.
  - `llm_user_message` (stub): production path where an LLM is prompted with
    "you are a user who is {trait} at level {alpha}", matching how a real
    persona-conditioned simulated user would be built.
"""
from __future__ import annotations

import random

from .trait_controller import Trait, TraitState, dominant_trait

_OPENERS = {
    Trait.IMPATIENCE: [
        "I don't have all day, {task}.",
        "Can we speed this up? {task}",
        "Still waiting -- {task}",
    ],
    Trait.SKEPTICISM: [
        "Are you sure about that? {task}",
        "That doesn't sound right. {task}",
        "I'm not convinced -- {task}",
    ],
    Trait.CONFUSION: [
        "Wait, I don't understand. {task}",
        "Sorry, can you explain that again? {task}",
        "I'm a bit lost -- {task}",
    ],
    Trait.INCOHERENCE: [
        "uh so like, {task}, i think? not sure honestly",
        "{task} -- or wait no, maybe not, i don't know",
    ],
}

_NEUTRAL = [
    "Hi, {task}",
    "Hello, I need help with this: {task}",
    "Following up -- {task}",
]


def template_user_message(task_description: str, state: TraitState, turn: int) -> str:
    trait, alpha = dominant_trait(state)

    if alpha < 0.35 or turn == 0:
        template = random.choice(_NEUTRAL)
    else:
        template = random.choice(_OPENERS[trait])

    return template.format(task=task_description)


async def llm_user_message(task_description: str, state: TraitState, history: list[dict]) -> str:
    """
    Production path: prompt an LLM with a system message describing the
    current trait mixture (state.as_dict()) and have it roleplay the user.
    Left as a stub -- swap in your provider here, following the same
    pattern as backend/app/agent.py.
    """
    raise NotImplementedError("Wire this up to your LLM provider of choice.")
