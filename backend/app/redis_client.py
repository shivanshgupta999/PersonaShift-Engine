"""
Redis holds the LIVE trait state for conversations that are still in
progress -- this is the NoSQL half of the data layer, deliberately separate
from Postgres (which holds durable, completed-run history).

Why split it this way: a running simulation may be updated many times a
second across concurrent Celery workers; you don't want every trait tick
hitting Postgres. Redis gives cheap, fast read/write for hot in-flight state,
while Postgres remains the source of truth for historical analytics once a
conversation completes -- the same "hot vs. durable" split a real
high-concurrency simulation platform needs.
"""
from __future__ import annotations

import json
import os

import redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
_client: redis.Redis | None = None


def get_client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(REDIS_URL, decode_responses=True)
    return _client


def set_live_state(conversation_id: str, state: dict, ttl_seconds: int = 3600) -> None:
    get_client().set(f"conv:{conversation_id}:state", json.dumps(state), ex=ttl_seconds)


def get_live_state(conversation_id: str) -> dict | None:
    raw = get_client().get(f"conv:{conversation_id}:state")
    return json.loads(raw) if raw else None


def clear_live_state(conversation_id: str) -> None:
    get_client().delete(f"conv:{conversation_id}:state")
