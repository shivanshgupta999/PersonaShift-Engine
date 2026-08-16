from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .db import get_session, init_db
from .models import Conversation
from .redis_client import get_live_state
from .scenarios import SCENARIOS, get_scenario
from .schemas import (
    ConversationOut,
    ConversationSummary,
    LiveStateOut,
    StartConversationRequest,
    StartConversationResponse,
)
from .tasks import run_simulation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("personasim")

app = FastAPI(
    title="Dynamic Persona Simulation API",
    description=(
        "A dynamic-alpha alternative to fixed-intensity persona simulation "
        "(inspired by, and extending, Collinear's TraitBasis)."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/scenarios")
def list_scenarios() -> dict:
    return {tid: t.description for tid, t in SCENARIOS.items()}


@app.post("/conversations", response_model=StartConversationResponse, status_code=202)
def start_conversation(req: StartConversationRequest) -> StartConversationResponse:
    try:
        task = get_scenario(req.task_id)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))

    with get_session() as session:
        convo = Conversation(task_id=task.task_id, task_description=task.description, status="running")
        session.add(convo)
        session.flush()
        conversation_id = convo.id

    # Hand off to a Celery worker -- API returns immediately (202 Accepted),
    # the caller polls GET /conversations/{id} or /live for progress.
    run_simulation.delay(conversation_id, task.task_id)

    return StartConversationResponse(conversation_id=conversation_id, task_id=task.task_id, status="running")


@app.get("/conversations", response_model=list[ConversationSummary])
def list_conversations(limit: int = 50) -> list[ConversationSummary]:
    with get_session() as session:
        rows = (
            session.query(Conversation)
            .order_by(Conversation.created_at.desc())
            .limit(limit)
            .all()
        )
        return [ConversationSummary.model_validate(r) for r in rows]


@app.get("/conversations/{conversation_id}", response_model=ConversationOut)
def get_conversation(conversation_id: str) -> ConversationOut:
    with get_session() as session:
        convo = session.get(Conversation, conversation_id)
        if convo is None:
            raise HTTPException(status_code=404, detail="conversation not found")
        # access turns while session is open, sorted for the trajectory chart
        turns = sorted(convo.turns, key=lambda t: t.turn_index)
        out = ConversationOut.model_validate(convo)
        out.turns = turns
        return out


@app.get("/conversations/{conversation_id}/live", response_model=LiveStateOut)
def get_live(conversation_id: str) -> LiveStateOut:
    """Poll this while a simulation is running for near-real-time trait
    trajectory updates, sourced from Redis rather than Postgres."""
    state = get_live_state(conversation_id)
    if state is None:
        return LiveStateOut(conversation_id=conversation_id, live=False)
    return LiveStateOut(conversation_id=conversation_id, live=True, **state)
