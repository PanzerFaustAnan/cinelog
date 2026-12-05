# Cinelog

A web app where I keep track of the movies and series I've watched, plus a wishlist of what I want to watch next.

I used to keep this list in Notepad, then in Google Sheets with an Apps Script form. That worked, but I was typing every title by hand and the only "info" was a Google search link. Cinelog replaces that: I search for a title, pick it, and the app pulls the poster, overview, ratings and links from TMDB for me.

> **Status:** just getting started. Right now the repo only sets up the database.

## Planned stack

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic
- **Database:** PostgreSQL
- **Frontend:** React (Vite)
- **Movie data:** TMDB API

## Running the database

I run PostgreSQL in Docker so anyone cloning the repo gets the same database with one command:

```bash
docker compose up db -d
```

It listens on port **5433** (not the usual 5432), so it doesn't clash with a PostgreSQL already installed on the machine.

To check it's up:

```bash
docker compose exec db psql -U cinelog -c "select version();"
```
