"""App settings.

Every configurable value lives here and is read from environment variables,
or from the .env file in the project root. That keeps secrets like the TMDB
key out of the code and out of git.
"""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> parents[2] is the project root, where .env lives.
# Using an absolute path means it works no matter which folder I start the
# server from.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    # Where PostgreSQL lives. "postgresql+psycopg" tells SQLAlchemy to use the
    # psycopg 3 driver. The default matches docker-compose.yml, so the app
    # also runs without a .env file.
    database_url: str = "postgresql+psycopg://cinelog:cinelog@localhost:5433/cinelog"

    # Not used yet. It is here so the setting exists from the start.
    tmdb_api_key: str = ""

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")


settings = Settings()
