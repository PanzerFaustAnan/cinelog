"""Database connection: the engine, sessions, and the base class for models."""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

# One engine (a pool of connections) for the whole app.
# - pool_pre_ping checks a connection is still alive before using it, which
#   avoids errors after the database restarts.
# - connect_timeout makes a failed connection give up after 3 s instead of
#   hanging, so the health check answers quickly when the database is down.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 3},
)

# A factory that makes new sessions bound to the engine.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """All my table models will inherit from this (from the next commit)."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: gives each request its own session and always
    closes it afterwards, even if the request raised an error."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
