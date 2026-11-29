
"""Camada de persistência utilizando SQLModel."""

from collections import Counter

from sqlmodel import Session, select

from app.auth.security import hash_password
from app.models import Attempt, Exercise, Topic, User


# --- Usuários ---

def create_user(
    session: Session,
    name: str,
    email: str,
    password: str,
    role: str = "student",
) -> User:
    email_norm = email.strip().lower()

    existing = session.exec(
        select(User).where(User.email == email_norm)
    ).first()

    if existing:
        raise ValueError("E-mail já cadastrado.")

    user = User(
        name=name.strip(),
        email=email_norm,
        hashed_password=hash_password(password),
        role=role,
    )

    session.add(user)
    session.flush()

    return user


def get_user_by_email(
    session: Session,
    email: str,
) -> User | None:
    email_norm = email.strip().lower()

    return session.exec(
        select(User).where(User.email == email_norm)
    ).first()


def get_user_by_id(
    session: Session,
    user_id: str,
) -> User | None:
    return session.get(User, user_id)


# --- Tópicos e Exercícios ---

def save_topic(
    session: Session,
    topic_id: str,
    title: str,
    description: str,
    level: int = 1,
) -> Topic:
    topic = session.get(Topic, topic_id)

    if topic:
        topic.title = title
        topic.description = description
        topic.level = level
    else:
        topic = Topic(
            id=topic_id,
            title=title,
            description=description,
            level=level,
        )

    session.add(topic)
    session.flush()

    return topic


def list_topics(session: Session) -> list[Topic]:
    return list(session.exec(select(Topic)).all())


def get_topic(
    session: Session,
    topic_id: str,
) -> Topic | None:
    return session.get(Topic, topic_id)


def save_exercise(
    session: Session,
    exercise_id: str,
    situation: str,
    suggestion: str,
    topic_id: str = "custom",
    level: int = 1,
    hint: str = "",
) -> None:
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

    exercise = session.get(Exercise, exercise_id)

    if exercise:
        exercise.topic_id = topic_id
        exercise.level = level
        exercise.situation = situation
        exercise.hint = hint
        exercise.suggestion = suggestion
    else:
        exercise = Exercise(
            id=exercise_id,
            topic_id=topic_id,
            level=level,
            situation=situation,
            hint=hint,
            suggestion=suggestion,
        )

    session.add(exercise)
    session.flush()


def get_exercise(
    session: Session,
    exercise_id: str,
) -> Exercise | None:
    return session.get(Exercise, exercise_id)


def list_exercises_by_topic(
    session: Session,
    topic_id: str,
) -> list[Exercise]:
    statement = select(Exercise).where(
        Exercise.topic_id == topic_id
    )

    return list(session.exec(statement).all())


# --- Tentativas e Estatísticas ---

def save_attempt(
    session: Session,
    user_id: str,
    user_name: str,
    exercise_id: str,
    topic_id: str,
    situation: str,
    answer: str,
    correct: bool,
    feedback: str,
    suggestion: str,
) -> Attempt:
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
    session.flush()

    return attempt


def list_attempts(
    session: Session,
    user_id: str | None = None,
) -> list[Attempt]:
    statement = select(Attempt).order_by(
        Attempt.created_at.desc()
    )

    if user_id is not None:
        statement = statement.where(
            Attempt.user_id == user_id
        )

    return list(session.exec(statement).all())


def get_stats(
    session: Session,
    user_id: str | None = None,
) -> dict:
    statement = select(Attempt)

    if user_id is not None:
        statement = statement.where(
            Attempt.user_id == user_id
        )

    items = session.exec(statement).all()

    total = len(items)
    correct_count = sum(1 for a in items if a.correct)
    incorrect_count = total - correct_count

    accuracy = (
        round((correct_count / total) * 100, 1)
        if total > 0
        else 0.0
    )

    errors_by_topic_counter: Counter[str] = Counter(
        a.topic_id for a in items if not a.correct
    )

    errors_by_topic = []

    for topic_id, error_count in (
        errors_by_topic_counter.most_common()
    ):
        topic = session.get(Topic, topic_id)

        errors_by_topic.append(
            {
                "topic_id": topic_id,
                "topic_title": topic.title if topic else topic_id,
                "errors": error_count,
            }
        )

    return {
        "total_attempts": total,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "accuracy_rate": accuracy,
        "errors_by_topic": errors_by_topic,
    }
