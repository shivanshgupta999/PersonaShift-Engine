"""
Distributed task queue setup. Each simulated conversation runs as its own
Celery task so many simulations can execute concurrently across workers --
this is the "coordinating heavy simulation tasks" piece of the SimLab-style
orchestration layer, not just a plain asyncio loop in a single process.
"""
from __future__ import annotations

import os

from celery import Celery

BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1")
RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")

celery_app = Celery(
    "personasim",
    broker=BROKER_URL,
    backend=RESULT_BACKEND,
    include=["app.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    task_time_limit=120,  # defensive: kill runaway simulations
)
