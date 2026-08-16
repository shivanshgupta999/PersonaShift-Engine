"""
Test isolation strategy:
  - Postgres -> swapped for in-memory SQLite (same SQLAlchemy models, no
    running Postgres needed to run the suite / in CI)
  - Redis -> swapped for fakeredis (no running Redis needed)
  - Celery -> configured to run tasks eagerly/synchronously, so `.delay()`
    calls execute inline during tests instead of needing a live worker

This keeps `pytest` runnable with zero external services, which matters
for a CI pipeline (see .github/workflows/ci.yml) while still exercising the
*real* application code end-to-end -- the same models, the same task logic,
the same API routes.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.db as db_module
import app.redis_client as redis_module
from app.celery_app import celery_app
from app.main import app as fastapi_app
from app.models import Base


@pytest.fixture(autouse=True)
def _isolated_sqlite_db(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    monkeypatch.setattr(db_module, "engine", engine)
    monkeypatch.setattr(db_module, "SessionLocal", TestSession)
    yield


@pytest.fixture(autouse=True)
def _fake_redis(monkeypatch):
    fakeredis = pytest.importorskip("fakeredis")
    client = fakeredis.FakeStrictRedis(decode_responses=True)
    monkeypatch.setattr(redis_module, "_client", client)
    monkeypatch.setattr(redis_module, "get_client", lambda: client)
    yield


@pytest.fixture(autouse=True)
def _eager_celery():
    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True
    yield
    celery_app.conf.task_always_eager = False


@pytest.fixture
def client():
    return TestClient(fastapi_app)
