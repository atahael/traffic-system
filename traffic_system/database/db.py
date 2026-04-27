from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


@lru_cache(maxsize=4)
def get_engine(database_url: str) -> Engine:
    return create_engine(
        database_url,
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
