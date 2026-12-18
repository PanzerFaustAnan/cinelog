# Cinelog

A web app where I keep track of the movies and series I've watched, plus a wishlist of what I want to watch next.

> **Status:** early development. The database runs in Docker, its tables are created with Alembic, the API has a health check and tests, and a React page shows whether everything is connected.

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

## Running the API

You need Python 3.10 or newer. From the project root:

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (PowerShell)
# source .venv/bin/activate        # macOS / Linux
pip install -r backend/requirements.txt
copy .env.example .env             # macOS / Linux: cp .env.example .env
cd backend
alembic upgrade head            # create or update the database tables
uvicorn app.main:app --reload
```

Then open http://localhost:8000/api/health. With the database running it answers:

```json
{"status": "ok", "database": "connected"}
```

If the database is down it answers with HTTP 503 and `"database": "unreachable"`. Interactive API docs are at http://localhost:8000/docs.

## Running the frontend

You need Node.js 20.19+ or 22.12+. With the API running, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The page asks the API whether the database is reachable and shows the answer. While developing, Vite forwards every `/api/...` request to the API on port 8000.

## Running the tests

The tests run against a separate PostgreSQL database, `cinelog_test`, so they never touch real data. Create it once (with the database container running):

```bash
docker compose exec db createdb -U cinelog cinelog_test
```

Then, from the `backend` folder:

```bash
pip install -r requirements-dev.txt
pytest
```
