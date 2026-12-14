"""Shared test setup.

The tests run against a real PostgreSQL database, because my tables use
PostgreSQL features (enums, check constraints) that a stand-in like SQLite
would not test properly. They use a separate database, cinelog_test, so my
real data is never touched.
"""
import os

# This must happen before anything imports app.config, otherwise the app
# would load my normal database address from .env. A real environment
# variable beats the .env file, so this one wins.
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://cinelog:cinelog@localhost:5433/cinelog_test",
)

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app.main import app

# Safety net: at the end, the tests drop every table. If the address ever
# pointed at a database not ending in "_test" (like my real one), I stop
# before touching it.
if not (make_url(os.environ["DATABASE_URL"]).database or "").endswith("_test"):
    raise RuntimeError("Tests must run on a database whose name ends in _test.")

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


@pytest.fixture(scope="session", autouse=True)
def migrated_database():
    """Build the tables once for the whole test run with my real migration,
    so the tests also prove the migration works. Drop them at the end."""
    config = Config(str(ALEMBIC_INI))
    command.upgrade(config, "head")
    yield
    command.downgrade(config, "base")


@pytest.fixture
def db():
    """A session whose changes are undone after each test, so every test
    starts with empty tables and tests can't affect each other."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db):
    """A fake browser for the API. Its requests use the test session above."""
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
