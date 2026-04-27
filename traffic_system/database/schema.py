from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    Index,
    MetaData,
    PrimaryKeyConstraint,
    String,
    Table,
)


def metadata() -> MetaData:
    return MetaData()


def traffic_events_table(meta: MetaData | None = None) -> Table:
    m = meta or metadata()
    t = Table(
        "traffic_events",
        m,
        Column("id", BigInteger, primary_key=True, autoincrement=True),
        Column("vehicle_id", String, nullable=False),
        Column("timestamp", DateTime(timezone=True), nullable=False),
        Column("city", String, nullable=False, default="Rabat"),
        Column("corridor_id", String, nullable=False),
        Column("lat", Float, nullable=False),
        Column("lon", Float, nullable=False),
        Column("speed_kmh", Float, nullable=False),
    )

    Index("ix_traffic_events_timestamp_desc", t.c.timestamp.desc())
    Index(
        "ix_traffic_events_timestamp_brin",
        t.c.timestamp,
        postgresql_using="brin",
    )
    Index("ix_traffic_events_city_ts_desc", t.c.city, t.c.timestamp.desc())
    Index("ix_traffic_events_corridor_ts_desc", t.c.corridor_id, t.c.timestamp.desc())
    Index(
        "ix_traffic_events_city_corridor_ts_desc",
        t.c.city,
        t.c.corridor_id,
        t.c.timestamp.desc(),
    )
    Index(
        "ix_traffic_events_city_vehicle_ts_desc",
        t.c.city,
        t.c.vehicle_id,
        t.c.timestamp.desc(),
    )
    return t


def traffic_vehicle_latest_table(meta: MetaData | None = None) -> Table:
    m = meta or metadata()
    t = Table(
        "traffic_vehicle_latest",
        m,
        Column("vehicle_id", String, nullable=False),
        Column("city", String, nullable=False, default="Rabat"),
        Column("timestamp", DateTime(timezone=True), nullable=False),
        Column("corridor_id", String, nullable=False),
        Column("lat", Float, nullable=False),
        Column("lon", Float, nullable=False),
        Column("speed_kmh", Float, nullable=False),
        PrimaryKeyConstraint("city", "vehicle_id", name="pk_traffic_vehicle_latest"),
    )

    Index("ix_vehicle_latest_city_ts_desc", t.c.city, t.c.timestamp.desc())
    Index(
        "ix_vehicle_latest_city_corridor_ts_desc",
        t.c.city,
        t.c.corridor_id,
        t.c.timestamp.desc(),
    )
    return t


def traffic_minute_rollups_table(meta: MetaData | None = None) -> Table:
    m = meta or metadata()
    t = Table(
        "traffic_minute_rollups",
        m,
        Column("city", String, nullable=False, default="Rabat"),
        Column("corridor_id", String, nullable=False),
        Column("minute", DateTime(timezone=True), nullable=False),
        Column("event_count", BigInteger, nullable=False, default=0),
        Column("speed_sum", Float, nullable=False, default=0.0),
        Column("latest_timestamp", DateTime(timezone=True), nullable=False),
        PrimaryKeyConstraint(
            "city",
            "corridor_id",
            "minute",
            name="pk_traffic_minute_rollups",
        ),
    )

    Index("ix_rollups_city_minute_desc", t.c.city, t.c.minute.desc())
    Index(
        "ix_rollups_city_corridor_minute_desc",
        t.c.city,
        t.c.corridor_id,
        t.c.minute.desc(),
    )
    return t
