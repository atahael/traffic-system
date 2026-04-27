from __future__ import annotations

import logging

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from traffic_system.config.settings import get_settings
from traffic_system.database.db import get_engine
from traffic_system.database.schema import (
    metadata,
    traffic_events_table,
    traffic_minute_rollups_table,
    traffic_vehicle_latest_table,
)
from traffic_system.logging_config import setup_logging


LOGGER = logging.getLogger(__name__)


def _backfill_realtime_tables(engine) -> None:
    with engine.begin() as conn:
        has_events = bool(
            conn.execute(text("SELECT EXISTS (SELECT 1 FROM traffic_events)")).scalar()
        )
        has_latest = bool(
            conn.execute(
                text("SELECT EXISTS (SELECT 1 FROM traffic_vehicle_latest)")
            ).scalar()
        )
        has_rollups = bool(
            conn.execute(
                text("SELECT EXISTS (SELECT 1 FROM traffic_minute_rollups)")
            ).scalar()
        )
        if not has_events or (has_latest and has_rollups):
            return

        if not has_latest:
            LOGGER.info("Backfilling traffic_vehicle_latest from traffic_events")
            conn.execute(
                text(
                    """
                    INSERT INTO traffic_vehicle_latest
                        (vehicle_id, city, timestamp, corridor_id, lat, lon, speed_kmh)
                    SELECT DISTINCT ON (city, vehicle_id)
                        vehicle_id, city, timestamp, corridor_id, lat, lon, speed_kmh
                    FROM traffic_events
                    ORDER BY city, vehicle_id, timestamp DESC
                    ON CONFLICT (city, vehicle_id) DO UPDATE SET
                        timestamp = EXCLUDED.timestamp,
                        corridor_id = EXCLUDED.corridor_id,
                        lat = EXCLUDED.lat,
                        lon = EXCLUDED.lon,
                        speed_kmh = EXCLUDED.speed_kmh
                    WHERE EXCLUDED.timestamp >= traffic_vehicle_latest.timestamp
                    """
                )
            )

        if not has_rollups:
            LOGGER.info("Backfilling traffic_minute_rollups from traffic_events")
            conn.execute(
                text(
                    """
                    INSERT INTO traffic_minute_rollups
                        (city, corridor_id, minute, event_count, speed_sum, latest_timestamp)
                    SELECT
                        city,
                        corridor_id,
                        date_trunc('minute', timestamp) AS minute,
                        COUNT(*) AS event_count,
                        SUM(speed_kmh) AS speed_sum,
                        MAX(timestamp) AS latest_timestamp
                    FROM traffic_events
                    GROUP BY city, corridor_id, date_trunc('minute', timestamp)
                    ON CONFLICT (city, corridor_id, minute) DO NOTHING
                    """
                )
            )


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)
    engine = get_engine(settings.database_url)
    meta = metadata()
    tables = [
        traffic_events_table(meta),
        traffic_vehicle_latest_table(meta),
        traffic_minute_rollups_table(meta),
    ]

    try:
        meta.create_all(engine)
        for table in tables:
            for index in table.indexes:
                index.create(bind=engine, checkfirst=True)
        _backfill_realtime_tables(engine)
    except SQLAlchemyError:
        LOGGER.exception("Database bootstrap failed")
        raise
    LOGGER.info("Database tables and indexes ready")
    print("OK : tables et index prets.")


if __name__ == "__main__":
    main()
