from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import Field, SQLModel


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(default_factory=lambda: f"user-{uuid4().hex[:8]}", primary_key=True)
    name: str
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role: str = Field(default="student")


class Topic(SQLModel, table=True):
    __tablename__ = "topics"

    id: str = Field(primary_key=True)
    title: str
    description: str
    level: int = Field(default=1)


class Exercise(SQLModel, table=True):
    __tablename__ = "exercises"

    id: str = Field(primary_key=True)
    topic_id: str = Field(foreign_key="topics.id", index=True)
    level: int = Field(default=1)
    situation: str
    hint: str = Field(default="")
    suggestion: str


class Attempt(SQLModel, table=True):
    __tablename__ = "attempts"

    id: str = Field(default_factory=lambda: f"att-{uuid4().hex[:8]}", primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    user_name: str
    exercise_id: str = Field(index=True)
    topic_id: str = Field(index=True)
    situation: str
    answer: str
    correct: bool
    feedback: str
    suggestion: str
    created_at: str = Field(default_factory=_utc_now_iso)