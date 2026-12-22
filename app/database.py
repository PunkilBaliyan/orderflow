"""Database connection settings."""

import os

from sqlalchemy import Engine, create_engine

DEFAULT_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/orderflow"


def get_database_url() -> str:
    """Read DATABASE_URL, and accept the plain postgersql:// from that psql uses."""
    url = os.environ.get("DATABASE_URL", DEFAULT_URL)
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


def make_engine(echo: bool = False) -> Engine:
    """Create the engine: the object tha owns the connections to postgreSQL"""
    return create_engine(get_database_url(), echo=echo)
