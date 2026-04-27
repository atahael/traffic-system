from __future__ import annotations

import logging
import math
from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime, timezone
from typing import Any

from psycopg2.extras import execute_values
from sqlalchemy.engine import Engine


LOGGER = logging.getLogger(__name__)

EVENT_COLUMNS = (
    "vehicle_id",
    "timestamp",
    "city",
    "corridor_id",
    "lat",
    "lon",
    "speed_kmh",
)


def _minute_floor(timestamp: datetime) -> datetime:
    return timestamp.replace(second=0, microsecond=0)


def _valid_float(value: Any, *, minimum: float, maximum: float) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(result) or result < minimum or result > maximum:
        return None
    return result


def _normalize_event(event: dict[str, Any]) -> tuple | None:
    try:
        timestamp = event["timestamp"]
        if not isinstance(timestamp, datetime):
            return None
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        else:
            timestamp = timestamp.astimezone(timezone.utc)
        vehicle_id = str(event["vehicle_id"]).strip()
        city = str(event["city"]).strip()
        corridor_id = str(event["corridor_id"]).strip()
        lat = _valid_float(event["lat"], minimum=-90.0, maximum=90.0)
        lon = _valid_float(event["lon"], minimum=-180.0, maximum=180.0)
        speed = _valid_float(event["speed_kmh"], minimum=0.0, maximum=240.0)
    except KeyError:
        return None

    if not vehicle_id or not city or not corridor_id:
        return None
    if lat is None or lon is None or speed is None:
        return None
    return (vehicle_id, timestamp, city, corridor_id, lat, lon, speed)


def _event_rows(batch: Iterable[dict[str, Any]]) -> tuple[list[tuple], int]:
    rows: list[tuple] = []
    dropped = 0
    for event in batch:
        normalized = _normalize_event(event)
        if normalized is None:
            dropped += 1
            continue
        rows.append(normalized)
    return rows, dropped


def _rollup_rows(rows: Iterable[tuple]) -> list[tuple]:
    grouped: dict[tuple[str, str, datetime], list[Any]] = defaultdict(
        lambda: [0, 0.0, None]
    )
    for row_values in rows:
        _, timestamp, city, corridor_id, _, _, speed_kmh = row_values
        key = (city, corridor_id, _minute_floor(timestamp))
        row = grouped[key]
        row[0] += 1
        row[1] += float(speed_kmh)
        latest = row[2]
        if latest is None or timestamp > latest:
            row[2] = timestamp

    return [
        (city, corridor_id, minute, event_count, speed_sum, latest_timestamp)
        for (city, corridor_id, minute), (
            event_count,
            speed_sum,
            latest_timestamp,
        ) in grouped.items()
    ]


def flush_traffic_batch(
    engine: Engine,
    batch: list[dict[str, Any]],
    *,
    page_size: int = 5000,
) -> int:
    if not batch:
        return 0

    event_rows, dropped = _event_rows(batch)
    if dropped:
        LOGGER.warning("Dropped %s invalid traffic events before ingestion", dropped)
    if not event_rows:
        batch.clear()
        return 0
    # rollups aggregate per minute / corridor
    rollup_rows = _rollup_rows(event_rows)

    # Build a deduplicated set of latest rows per (city, vehicle_id).
    # This prevents PostgreSQL error when the same (city, vehicle_id)
    # appears multiple times in a single INSERT ... ON CONFLICT statement
    # which cannot update the same row more than once.
    latest_map: dict[tuple[str, str], tuple] = {}
    for row in event_rows:
        vehicle_id, timestamp, city = row[0], row[1], row[2]
        key = (city, vehicle_id)
        prev = latest_map.get(key)
        if prev is None or timestamp > prev[1]:
            latest_map[key] = row
    latest_rows = list(latest_map.values())
    page_size = max(100, min(50_000, int(page_size)))

    raw = engine.raw_connection()
    try:
        with raw.cursor() as cursor:
            execute_values(
                cursor,
                """
                INSERT INTO traffic_events
                    (vehicle_id, timestamp, city, corridor_id, lat, lon, speed_kmh)
                VALUES %s
                """,
                event_rows,
                page_size=page_size,
            )
            execute_values(
                cursor,
                """
                INSERT INTO traffic_vehicle_latest
                    (vehicle_id, timestamp, city, corridor_id, lat, lon, speed_kmh)
                VALUES %s
                ON CONFLICT (city, vehicle_id) DO UPDATE SET
                    timestamp = EXCLUDED.timestamp,
                    corridor_id = EXCLUDED.corridor_id,
                    lat = EXCLUDED.lat,
                    lon = EXCLUDED.lon,
                    speed_kmh = EXCLUDED.speed_kmh
                WHERE EXCLUDED.timestamp >= traffic_vehicle_latest.timestamp
                """,
                latest_rows,
                page_size=page_size,
            )
            execute_values(
                cursor,
                """
                INSERT INTO traffic_minute_rollups
                    (city, corridor_id, minute, event_count, speed_sum, latest_timestamp)
                VALUES %s
                ON CONFLICT (city, corridor_id, minute) DO UPDATE SET
                    event_count = traffic_minute_rollups.event_count + EXCLUDED.event_count,
                    speed_sum = traffic_minute_rollups.speed_sum + EXCLUDED.speed_sum,
                    latest_timestamp = GREATEST(
                        traffic_minute_rollups.latest_timestamp,
                        EXCLUDED.latest_timestamp
                    )
                """,
                rollup_rows,
                page_size=page_size,
            )
        raw.commit()
    except Exception:
        raw.rollback()
        LOGGER.exception("Traffic batch ingestion failed; transaction rolled back")
        raise
    finally:
        raw.close()

    batch.clear()
    return len(event_rows)
