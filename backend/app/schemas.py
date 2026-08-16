from __future__ import annotations

import datetime as dt

from pydantic import BaseModel


class StartConversationRequest(BaseModel):
    task_id: str


class StartConversationResponse(BaseModel):
    conversation_id: str
    task_id: str
    status: str


class TurnOut(BaseModel):
    turn_index: int
    user_message: str
    agent_reply: str
    reply_quality: float
    trait_alphas: dict[str, float] = {}

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: str
    task_id: str
    task_description: str
    status: str
    final_quality: float | None
    created_at: dt.datetime
    completed_at: dt.datetime | None
    turns: list[TurnOut] = []

    class Config:
        from_attributes = True


class ConversationSummary(BaseModel):
    id: str
    task_id: str
    status: str
    final_quality: float | None
    created_at: dt.datetime

    class Config:
        from_attributes = True


class LiveStateOut(BaseModel):
    conversation_id: str
    live: bool
    turn_index: int | None = None
    trait_alphas: dict[str, float] | None = None
    last_quality: float | None = None
