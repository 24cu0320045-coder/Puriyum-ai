"""Database: local SQLite, production PostgreSQL — code maaradhu, URL mattum maarum."""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Additive-only migration: pudhu table create, pazhaya data delete aagaadhu.
    Alembic-ready note docs/DEPLOYMENT_GUIDE.md la irukku."""
    from sqlalchemy import inspect, text
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    cols = {c["name"] for c in inspect(engine).get_columns("learners")}
    if "user_id" not in cols:  # Release 1 claim column, existing rows safe
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE learners ADD COLUMN user_id INTEGER"))
    ucols = {c["name"] for c in inspect(engine).get_columns("users")}
    if "phone" not in ucols:  # Firebase OTP column, existing rows safe
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN phone VARCHAR(20)"))
