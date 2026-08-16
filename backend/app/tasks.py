from __future__ import annotations

import datetime as dt

from .agent import mock_agent_reply
from .celery_app import celery_app
from .db import get_session
from .models import Conversation, Turn
from .redis_client import set_live_state, clear_live_state
from .scenarios import get_scenario
from .simulated_user import template_user_message
from .trait_controller import TraitState, update_traits
from .verifier import heuristic_quality, is_task_complete

MAX_TURNS = 6


@celery_app.task(bind=True, name="tasks.run_simulation")
def run_simulation(self, conversation_id: str, task_id: str) -> dict:
    """
    Runs one full simulated conversation:
      loop: simulated user speaks (tone driven by CURRENT trait state)
            -> target agent replies
            -> verifier scores the reply
            -> trait state updates dynamically for the NEXT turn
    Persists each turn to Postgres and mirrors live state to Redis so a
    dashboard can poll an in-progress run.
    """
    task = get_scenario(task_id)
    state = TraitState()

    with get_session() as session:
        convo = session.get(Conversation, conversation_id)
        if convo is None:
            raise ValueError(f"Conversation {conversation_id} not found")

        final_quality = 0.0
        for turn_index in range(MAX_TURNS):
            user_message = template_user_message(task.description, state, turn_index)
            agent_reply = mock_agent_reply(task.description, user_message, turn_index)
            quality = heuristic_quality(task, agent_reply)
            state = update_traits(state, quality)

            turn = Turn(
                conversation_id=convo.id,
                turn_index=turn_index,
                user_message=user_message,
                agent_reply=agent_reply,
                reply_quality=quality,
                trait_alphas=state.as_dict(),
            )
            session.add(turn)
            session.flush()

            set_live_state(convo.id, {
                "turn_index": turn_index,
                "trait_alphas": state.as_dict(),
                "last_quality": quality,
            })

            final_quality = quality
            if is_task_complete(task, agent_reply):
                break

        convo.status = "success" if is_task_complete(task, agent_reply) else "failed"
        convo.final_quality = final_quality
        convo.completed_at = dt.datetime.utcnow()
        session.add(convo)

    clear_live_state(conversation_id)
    return {"conversation_id": conversation_id, "status": convo.status, "turns": turn_index + 1}
