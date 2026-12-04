from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url


@lru_cache(maxsize=4)
def get_engine(database_url: str) -> Engine:
    url = make_url(database_url)
    if url.drivername == "postgresql":
        # Ingestion uses psycopg2's execute_values. SQLAlchemy 2.1 otherwise
        # defaults bare postgresql:// URLs to the separate psycopg 3 driver.
        url = url.set(drivername="postgresql+psycopg2")
    return create_engine(
        url,
        connect_args={
            "application_name": "traffic-system",
            "connect_timeout": 10,
        },
        future=True,
        max_overflow=30,
        pool_pre_ping=True,
        pool_recycle=1800,
        pool_size=10,
        pool_timeout=15,
    )
