from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import String, Float, Integer, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _uuid() -> str:
    return str(uuid.uuid4())


class Conversation(Base):
    """One simulation run: a task attempted by the target agent against a
    dynamically-escalating simulated user."""
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    task_id: Mapped[str] = mapped_column(String, index=True)
    task_description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="running")  # running | success | failed
    final_quality: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow)
    completed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)

    turns: Mapped[list["Turn"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class Turn(Base):
    """A single (user_message, agent_reply, trait_state_after) triple --
    this is what powers the trait-trajectory chart in the dashboard."""
    __tablename__ = "turns"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    turn_index: Mapped[int] = mapped_column(Integer)
    user_message: Mapped[str] = mapped_column(Text)
    agent_reply: Mapped[str] = mapped_column(Text)
    reply_quality: Mapped[float] = mapped_column(Float)
    trait_alphas: Mapped[dict] = mapped_column(JSON, default=dict)  # {"impatience": 0.42, ...}
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow)

    conversation: Mapped["Conversation"] = relationship(back_populates="turns")
