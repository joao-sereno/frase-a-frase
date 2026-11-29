from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine, select

from app.auth.security import hash_password
from app.config import get_settings
from app.models import Exercise, Topic, User
from app.seed import DEMO_USERS, SEED_EXERCISES, SEED_TOPICS

settings = get_settings()

db_url = settings.database_url
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)

connect_args = {"check_same_thread": False} if db_url.startswith("sqlite") else {}
engine = create_engine(db_url, connect_args=connect_args, pool_pre_ping=True)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def init_db() -> None:
    """Cria as tabelas no banco e insere os dados iniciais sem duplicar."""
    SQLModel.metadata.create_all(engine)

    with Session(engine, autoflush=False) as session:
        for t in SEED_TOPICS:
            exists = session.exec(select(Topic).where(Topic.id == t["id"])).first()
            if not exists:
                session.add(
                    Topic(
                        id=t["id"],
                        title=t["title"],
                        description=t["description"],
                        level=t["level"],
                    )
                )

        session.flush()

        for ex_id, data in SEED_EXERCISES.items():
            exists = session.exec(select(Exercise).where(Exercise.id == ex_id)).first()
            if not exists:
                session.add(
                    Exercise(
                        id=ex_id,
                        topic_id=data["topic_id"],
                        level=data["level"],
                        situation=data["situation"],
                        hint=data["hint"],
                        suggestion=data["suggestion"],
                    )
                )

        for u in DEMO_USERS:
            email_norm = u["email"].strip().lower()
            exists = session.exec(select(User).where(User.email == email_norm)).first()
            if not exists:
                session.add(
                    User(
                        id=u["id"],
                        name=u["name"],
                        email=email_norm,
                        hashed_password=hash_password(u["password"]),
                        role=u["role"],
                    )
                )

        session.commit()