"""Camada de persistência com SQLModel conectada ao banco de dados (Neon/SQLite)."""
from collections import Counter
from dataclasses import dataclass

from sqlmodel import Session, select

from app.auth.security import hash_password
from app.database import engine
from app.models import Attempt, Exercise, Topic, User


@dataclass(frozen=True)
class UserRecord:
    id: str
    name: str
    email: str
    hashed_password: str
    role: str


@dataclass(frozen=True)
class TopicRecord:
    id: str
    title: str
    description: str
    level: int


@dataclass(frozen=True)
class StoredExercise:
    id: str
    topic_id: str
    level: int
    hint: str
    situation: str
    suggestion: str


@dataclass(frozen=True)
class AttemptRecord:
    id: str
    user_id: str
    user_name: str
    exercise_id: str
    topic_id: str
    situation: str
    answer: str
    correct: bool
    feedback: str
    suggestion: str
    created_at: str


def _to_user_record(u: User) -> UserRecord:
    return UserRecord(
        id=u.id,
        name=u.name,
        email=u.email,
        hashed_password=u.hashed_password,
        role=u.role,
    )


def _to_topic_record(t: Topic) -> TopicRecord:
    return TopicRecord(
        id=t.id,
        title=t.title,
        description=t.description,
        level=t.level,
    )


def _to_stored_exercise(ex: Exercise) -> StoredExercise:
    return StoredExercise(
        id=ex.id,
        topic_id=ex.topic_id,
        level=ex.level,
        hint=ex.hint,
        situation=ex.situation,
        suggestion=ex.suggestion,
    )


def _to_attempt_record(a: Attempt) -> AttemptRecord:
    return AttemptRecord(
        id=a.id,
        user_id=a.user_id,
        user_name=a.user_name,
        exercise_id=a.exercise_id,
        topic_id=a.topic_id,
        situation=a.situation,
        answer=a.answer,
        correct=a.correct,
        feedback=a.feedback,
        suggestion=a.suggestion,
        created_at=a.created_at,
    )


# --- Usuários ---

def create_user(name: str, email: str, password: str, role: str = "student") -> UserRecord:
    email_norm = email.strip().lower()
    with Session(engine) as session:
        existing = session.exec(select(User).where(User.email == email_norm)).first()
        if existing:
            raise ValueError("E-mail já cadastrado!!")
        user = User(
            name=name.strip(),
            email=email_norm,
            hashed_password=hash_password(password),
            role=role,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return _to_user_record(user)


def get_user_by_email(email: str) -> UserRecord | None:
    email_norm = email.strip().lower()
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == email_norm)).first()
        return _to_user_record(user) if user else None


def get_user_by_id(user_id: str) -> UserRecord | None:
    with Session(engine) as session:
        user = session.get(User, user_id)
        return _to_user_record(user) if user else None


# --- Tópicos e Exercícios ---

def save_topic(topic_id: str, title: str, description: str, level: int = 1) -> TopicRecord:
    with Session(engine) as session:
        topic = session.get(Topic, topic_id)
        if topic:
            topic.title = title
            topic.description = description
            topic.level = level
        else:
            topic = Topic(id=topic_id, title=title, description=description, level=level)
            session.add(topic)
        session.commit()
        session.refresh(topic)
        return _to_topic_record(topic)


def list_topics() -> list[TopicRecord]:
    with Session(engine) as session:
        topics = session.exec(select(Topic)).all()
        return [_to_topic_record(t) for t in topics]


def get_topic(topic_id: str) -> TopicRecord | None:
    with Session(engine) as session:
        topic = session.get(Topic, topic_id)
        return _to_topic_record(topic) if topic else None


def save_exercise(
    exercise_id: str,
    situation: str,
    suggestion: str,
    topic_id: str = "custom",
    level: int = 1,
    hint: str = "",
) -> None:
    with Session(engine) as session:
        # Garante que o tópico 'custom' exista caso seja um exercício avulso
        if not session.get(Topic, topic_id):
            session.add(
                Topic(
                    id=topic_id,
                    title="Exercícios Personalizados",
                    description="Exercícios avulsos criados sob demanda.",
                    level=1,
                )
            )
            session.flush()

        ex = session.get(Exercise, exercise_id)
        if ex:
            ex.topic_id = topic_id
            ex.level = level
            ex.situation = situation
            ex.hint = hint
            ex.suggestion = suggestion
        else:
            ex = Exercise(
                id=exercise_id,
                topic_id=topic_id,
                level=level,
                situation=situation,
                hint=hint,
                suggestion=suggestion,
            )
            session.add(ex)
        session.commit()


def get_exercise(exercise_id: str) -> StoredExercise | None:
    with Session(engine) as session:
        ex = session.get(Exercise, exercise_id)
        return _to_stored_exercise(ex) if ex else None


def list_exercises_by_topic(topic_id: str) -> list[StoredExercise]:
    with Session(engine) as session:
        exercises = session.exec(select(Exercise).where(Exercise.topic_id == topic_id)).all()
        return [_to_stored_exercise(ex) for ex in exercises]


# --- Tentativas e Estatísticas ---

def save_attempt(
    user_id: str,
    user_name: str,
    exercise_id: str,
    topic_id: str,
    situation: str,
    answer: str,
    correct: bool,
    feedback: str,
    suggestion: str,
) -> AttemptRecord:
    with Session(engine) as session:
        attempt = Attempt(
            user_id=user_id,
            user_name=user_name,
            exercise_id=exercise_id,
            topic_id=topic_id,
            situation=situation,
            answer=answer,
            correct=correct,
            feedback=feedback,
            suggestion=suggestion,
        )
        session.add(attempt)
        session.commit()
        session.refresh(attempt)
        return _to_attempt_record(attempt)


def list_attempts(user_id: str | None = None) -> list[AttemptRecord]:
    with Session(engine) as session:
        stmt = select(Attempt).order_by(Attempt.created_at.desc())
        if user_id is not None:
            stmt = stmt.where(Attempt.user_id == user_id)
        items = session.exec(stmt).all()
        return [_to_attempt_record(a) for a in items]


def get_stats(user_id: str | None = None) -> dict:
    with Session(engine) as session:
        stmt = select(Attempt)
        if user_id is not None:
            stmt = stmt.where(Attempt.user_id == user_id)
        items = session.exec(stmt).all()

        total = len(items)
        correct_count = sum(1 for a in items if a.correct)
        incorrect_count = total - correct_count
        accuracy = round((correct_count / total) * 100, 1) if total > 0 else 0.0

        errors_by_topic_counter: Counter[str] = Counter(
            a.topic_id for a in items if not a.correct
        )
        errors_by_topic = []
        for t_id, err_count in errors_by_topic_counter.most_common():
            topic = session.get(Topic, t_id)
            errors_by_topic.append(
                {
                    "topic_id": t_id,
                    "topic_title": topic.title if topic else t_id,
                    "errors": err_count,
                }
            )

        return {
            "total_attempts": total,
            "correct_count": correct_count,
            "incorrect_count": incorrect_count,
            "accuracy_rate": accuracy,
            "errors_by_topic": errors_by_topic,
        }