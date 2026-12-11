"""Database tables.

The main idea: facts about a movie or series (title, year, poster...) come
from TMDB and are the same for everybody, so they live once in `titles`.
Everything personal (my status, rating, notes) lives in `entries` and points
to a title and a user. Many users can track the same title without copying
its data.
"""
import enum
from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MediaType(str, enum.Enum):
    movie = "movie"
    tv = "tv"


class EntryStatus(str, enum.Enum):
    wishlist = "wishlist"
    watching = "watching"
    watched = "watched"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    # I only ever store a hash of the password, never the password itself.
    hashed_password: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    entries: Mapped[list["Entry"]] = relationship(back_populates="user")


class Collection(Base):
    """A franchise, e.g. "Ice Age Collection". TMDB groups films this way,
    which later lets me show "4 of 5 watched"."""

    __tablename__ = "collections"

    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[int] = mapped_column(unique=True)
    name: Mapped[str] = mapped_column(String(255))

    titles: Mapped[list["Title"]] = relationship(back_populates="collection")


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


# Link table for "a title has many genres, a genre has many titles".
# It only holds the two IDs, so it doesn't need its own class.
title_genres = Table(
    "title_genres",
    Base.metadata,
    Column("title_id", ForeignKey("titles.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True),
)


class Title(Base):
    """A movie or series as TMDB describes it."""

    __tablename__ = "titles"

    id: Mapped[int] = mapped_column(primary_key=True)
    # TMDB numbers movies and series separately, so the same number can be
    # both a movie and a series. The pair (tmdb_id, media_type) is unique.
    tmdb_id: Mapped[int] = mapped_column()
    media_type: Mapped[MediaType] = mapped_column(Enum(MediaType, name="media_type"))
    title: Mapped[str] = mapped_column(String(500))
    original_title: Mapped[str | None] = mapped_column(String(500))
    release_year: Mapped[int | None] = mapped_column(SmallInteger)
    overview: Mapped[str | None] = mapped_column(Text)
    poster_path: Mapped[str | None] = mapped_column(String(255))
    runtime_minutes: Mapped[int | None] = mapped_column(Integer)
    imdb_id: Mapped[str | None] = mapped_column(String(20))
    tmdb_rating: Mapped[float | None] = mapped_column(Numeric(3, 1))
    collection_id: Mapped[int | None] = mapped_column(ForeignKey("collections.id"))
    # When I last copied this row from TMDB, so I know when it's out of date.
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    collection: Mapped[Collection | None] = relationship(back_populates="titles")
    genres: Mapped[list[Genre]] = relationship(secondary=title_genres)

    __table_args__ = (
        UniqueConstraint("tmdb_id", "media_type", name="uq_titles_tmdb_id_media_type"),
    )


class Entry(Base):
    """One user's relationship with one title: wishlist, watching or watched."""

    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    title_id: Mapped[int] = mapped_column(ForeignKey("titles.id"))
    status: Mapped[EntryStatus] = mapped_column(Enum(EntryStatus, name="entry_status"))
    rating: Mapped[int | None] = mapped_column(SmallInteger)
    notes: Mapped[str | None] = mapped_column(Text)
    # Can be empty on purpose: my old spreadsheet has no watch dates.
    watched_on: Mapped[date | None] = mapped_column(Date)
    rewatch_count: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="entries")
    title: Mapped[Title] = relationship()
    progress: Mapped["SeriesProgress | None"] = relationship(
        back_populates="entry", cascade="all, delete-orphan"
    )

    __table_args__ = (
        # One entry per user per title. A rewatch increases rewatch_count
        # instead of adding a second row.
        UniqueConstraint("user_id", "title_id", name="uq_entries_user_title"),
        CheckConstraint("rating BETWEEN 1 AND 10", name="ck_entries_rating_range"),
        # My main screens are "my wishlist" and "my watched list", which
        # filter by exactly these two columns.
        Index("ix_entries_user_status", "user_id", "status"),
    )


class SeriesProgress(Base):
    """Where I am in a series I'm watching."""

    __tablename__ = "series_progress"

    entry_id: Mapped[int] = mapped_column(
        ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True
    )
    season: Mapped[int] = mapped_column(SmallInteger)
    episode: Mapped[int] = mapped_column(SmallInteger)

    entry: Mapped[Entry] = relationship(back_populates="progress")
