"""The rules the database itself must enforce."""
import pytest
from sqlalchemy import delete, select
from sqlalchemy.exc import DataError, IntegrityError

from app.models import Entry, EntryStatus, MediaType, Title, User


@pytest.fixture
def user_and_title(db):
    user = User(email="me@example.com", hashed_password="not-a-real-hash")
    title = Title(tmdb_id=374720, media_type=MediaType.movie, title="Dunkirk")
    db.add_all([user, title])
    db.flush()
    return user, title


def test_entry_is_saved_with_defaults(db, user_and_title):
    user, title = user_and_title
    db.add(Entry(user_id=user.id, title_id=title.id, status=EntryStatus.wishlist))
    db.flush()
    entry = db.scalars(select(Entry)).one()
    assert entry.status is EntryStatus.wishlist
    assert entry.rewatch_count == 0
    assert entry.title.title == "Dunkirk"


def test_one_entry_per_user_per_title(db, user_and_title):
    user, title = user_and_title
    db.add(Entry(user_id=user.id, title_id=title.id, status=EntryStatus.watched))
    db.flush()
    db.add(Entry(user_id=user.id, title_id=title.id, status=EntryStatus.wishlist))
    with pytest.raises(IntegrityError):
        db.flush()


def test_rating_must_be_between_1_and_10(db, user_and_title):
    user, title = user_and_title
    db.add(
        Entry(user_id=user.id, title_id=title.id, status=EntryStatus.watched, rating=11)
    )
    with pytest.raises(IntegrityError):
        db.flush()


def test_status_only_accepts_known_values(db, user_and_title):
    user, title = user_and_title
    db.execute(
        Entry.__table__.insert().values(user_id=user.id, title_id=title.id, status="watched")
    )
    with pytest.raises(DataError):
        db.execute(Entry.__table__.update().values(status="dropped"))


def test_same_tmdb_number_allowed_for_movie_and_series(db, user_and_title):
    # TMDB numbers movies and series separately, so this is a different title.
    db.add(Title(tmdb_id=374720, media_type=MediaType.tv, title="Some series"))
    db.flush()


def test_same_tmdb_title_twice_is_refused(db, user_and_title):
    db.add(Title(tmdb_id=374720, media_type=MediaType.movie, title="Duplicate"))
    with pytest.raises(IntegrityError):
        db.flush()


def test_deleting_a_user_deletes_their_entries(db, user_and_title):
    user, title = user_and_title
    db.add(Entry(user_id=user.id, title_id=title.id, status=EntryStatus.watched))
    db.flush()
    # Delete straight in the database, so it's PostgreSQL's ON DELETE CASCADE
    # that removes the entries, not Python.
    db.execute(delete(User).where(User.id == user.id))
    db.expire_all()
    assert db.scalars(select(Entry)).all() == []
