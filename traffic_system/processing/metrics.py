from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _reference_time(reference_time: datetime | None) -> datetime:
    return reference_time or _now_utc()


def _positive_int(value: int, default: int = 1) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(1, parsed)


def _minute_floor(value: datetime) -> datetime:
    return value.replace(second=0, microsecond=0)


def _corridor_filter(corridor_id: str | None, alias: str = "") -> tuple[str, dict]:
    if not corridor_id:
        return "", {}
    prefix = f"{alias}." if alias else ""
    return f"AND {prefix}corridor_id = :corridor_id", {"corridor_id": corridor_id}


def congestion_index(avg_speed_kmh: float, free_flow_speed_kmh: float) -> float:
    if free_flow_speed_kmh <= 0:
        return 0.0
    ci = 1.0 - (avg_speed_kmh / free_flow_speed_kmh)
    return float(max(0.0, min(1.0, ci)))


def congestion_label(ci: float) -> str:
    if ci < 0.25:
        return "FAIBLE"
    if ci < 0.5:
        return "MOYEN"
    return "ELEVE"


@dataclass(frozen=True)
class LiveMetrics:
    avg_speed_kmh: float
    active_vehicles: int
    events_per_min: float
    congestion_index: float
    congestion_level: str


def fetch_live_metrics(
    engine: Engine,
    *,
    city: str,
    corridor_id: str | None,
    window_minutes: int,
    free_flow_speed_kmh: float,
    reference_time: datetime | None = None,
) -> LiveMetrics:
    window_minutes = _positive_int(window_minutes)
    reference = _reference_time(reference_time)
    window_start = reference - timedelta(minutes=window_minutes)
    rollup_start = _minute_floor(window_start)
    where_corridor, corridor_params = _corridor_filter(corridor_id)
    vehicle_reference_filter = ""
    rollup_reference_filter = ""
    params = {
        "city": city,
        "window_start": window_start,
        "rollup_start": rollup_start,
        **corridor_params,
    }
    if reference_time is not None:
        vehicle_reference_filter = "AND timestamp <= :reference_time"
        rollup_reference_filter = "AND latest_timestamp <= :reference_time"
        params["reference_time"] = reference

    q = text(
        f"""
        WITH vehicle_stats AS (
            SELECT
                AVG(speed_kmh) AS avg_speed_kmh,
                COUNT(*) AS active_vehicles
            FROM traffic_vehicle_latest
            WHERE city = :city
              AND timestamp >= :window_start
              {vehicle_reference_filter}
              {where_corridor}
        ),
        event_stats AS (
            SELECT
                COALESCE(SUM(event_count), 0) AS event_count,
                CASE
                    WHEN COALESCE(SUM(event_count), 0) > 0
                    THEN SUM(speed_sum) / SUM(event_count)
                    ELSE NULL
                END AS avg_speed_kmh
            FROM traffic_minute_rollups
            WHERE city = :city
              AND minute >= :rollup_start
              {rollup_reference_filter}
              {where_corridor}
        )
        SELECT
            COALESCE(event_stats.avg_speed_kmh, vehicle_stats.avg_speed_kmh) AS avg_speed_kmh,
            vehicle_stats.active_vehicles,
            event_stats.event_count
        FROM vehicle_stats CROSS JOIN event_stats
        """
    )

    with engine.begin() as conn:
        row = conn.execute(q, params).mappings().first()

    row = row or {}
    avg_speed = float(row.get("avg_speed_kmh") or 0.0)
    active_vehicles = int(row.get("active_vehicles") or 0)
    event_count = int(row.get("event_count") or 0)
    events_per_min = float(event_count / max(1, window_minutes))

    ci = congestion_index(avg_speed, free_flow_speed_kmh)
    return LiveMetrics(
        avg_speed_kmh=avg_speed,
        active_vehicles=active_vehicles,
        events_per_min=events_per_min,
        congestion_index=ci,
        congestion_level=congestion_label(ci),
    )


def fetch_minute_rollup(
    engine: Engine,
    *,
    city: str,
    corridor_id: str | None,
    since_minutes: int,
    free_flow_speed_kmh: float,
    reference_time: datetime | None = None,
) -> pd.DataFrame:
    since_minutes = _positive_int(since_minutes)
    reference = _reference_time(reference_time)
    window_start = _minute_floor(reference - timedelta(minutes=since_minutes))
    where_corridor, corridor_params = _corridor_filter(corridor_id)
    params = {"city": city, "window_start": window_start, **corridor_params}
    reference_filter = ""
    if reference_time is not None:
        reference_filter = "AND latest_timestamp <= :reference_time"
        params["reference_time"] = reference

    q = text(
        f"""
        SELECT
          minute,
          CASE
            WHEN SUM(event_count) > 0 THEN SUM(speed_sum) / SUM(event_count)
            ELSE 0
          END AS avg_speed_kmh,
          SUM(event_count) AS active_vehicles,
          SUM(event_count) AS event_count
        FROM traffic_minute_rollups
        WHERE city = :city
          AND minute >= :window_start
          {reference_filter}
          {where_corridor}
        GROUP BY minute
        ORDER BY minute ASC
        """
    )

    with engine.begin() as conn:
        df = pd.read_sql(q, conn, params=params)

    if df.empty:
        return df

    df["minute"] = pd.to_datetime(df["minute"], utc=True)
    df["avg_speed_kmh"] = df["avg_speed_kmh"].astype(float)
    df["active_vehicles"] = df["active_vehicles"].astype(int)
    df["event_count"] = df["event_count"].astype(int)
    df["events_per_min"] = df["event_count"].astype(float)
    df["congestion_index"] = 1.0 - (
        df["avg_speed_kmh"] / max(1.0, float(free_flow_speed_kmh))
    )
    df["congestion_index"] = df["congestion_index"].clip(lower=0.0, upper=1.0)
    df["congestion_level"] = df["congestion_index"].apply(congestion_label)
    return df


def fetch_recent_points(
    engine: Engine,
    *,
    city: str,
    corridor_id: str | None,
    minutes: int,
    limit: int = 3000,
    reference_time: datetime | None = None,
) -> pd.DataFrame:
    minutes = _positive_int(minutes)
    reference = _reference_time(reference_time)
    window_start = reference - timedelta(minutes=minutes)
    where_corridor, corridor_params = _corridor_filter(corridor_id)
    reference_filter = ""
    params = {
        "city": city,
        "window_start": window_start,
        "limit": max(1, int(limit)),
        **corridor_params,
    }
    if reference_time is not None:
        reference_filter = "AND timestamp <= :reference_time"
        params["reference_time"] = reference

    q = text(
        f"""
        SELECT timestamp, vehicle_id, corridor_id, lat, lon, speed_kmh
        FROM traffic_vehicle_latest
        WHERE city = :city
          AND timestamp >= :window_start
          {reference_filter}
          {where_corridor}
        ORDER BY timestamp DESC
        LIMIT :limit
        """
    )

    with engine.begin() as conn:
        df = pd.read_sql(q, conn, params=params)

    if df.empty:
        return df
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def fetch_corridor_summary(
    engine: Engine,
    *,
    city: str,
    window_minutes: int,
    reference_time: datetime | None = None,
) -> pd.DataFrame:
    window_minutes = _positive_int(window_minutes)
    reference = _reference_time(reference_time)
    window_start = reference - timedelta(minutes=window_minutes)
    rollup_start = _minute_floor(window_start)
    vehicle_reference_filter = ""
    rollup_reference_filter = ""
    params = {
        "city": city,
        "window_start": window_start,
        "rollup_start": rollup_start,
    }
    if reference_time is not None:
        vehicle_reference_filter = "AND timestamp <= :reference_time"
        rollup_reference_filter = "AND latest_timestamp <= :reference_time"
        params["reference_time"] = reference

    q = text(
        f"""
        WITH vehicle_stats AS (
            SELECT
                corridor_id,
                AVG(speed_kmh) AS avg_speed_kmh,
                COUNT(*) AS active_vehicles,
                MAX(timestamp) AS latest_timestamp
            FROM traffic_vehicle_latest
            WHERE city = :city
              AND timestamp >= :window_start
              {vehicle_reference_filter}
            GROUP BY corridor_id
        ),
        event_stats AS (
            SELECT
                corridor_id,
                SUM(event_count) AS event_count,
                CASE
                    WHEN SUM(event_count) > 0 THEN SUM(speed_sum) / SUM(event_count)
                    ELSE NULL
                END AS avg_speed_kmh,
                MAX(latest_timestamp) AS latest_timestamp
            FROM traffic_minute_rollups
            WHERE city = :city
              AND minute >= :rollup_start
              {rollup_reference_filter}
            GROUP BY corridor_id
        )
        SELECT
            COALESCE(vehicle_stats.corridor_id, event_stats.corridor_id) AS corridor_id,
            COALESCE(event_stats.avg_speed_kmh, vehicle_stats.avg_speed_kmh, 0) AS avg_speed_kmh,
            COALESCE(vehicle_stats.active_vehicles, 0) AS active_vehicles,
            COALESCE(event_stats.event_count, 0) AS event_count,
            COALESCE(
                GREATEST(vehicle_stats.latest_timestamp, event_stats.latest_timestamp),
                vehicle_stats.latest_timestamp,
                event_stats.latest_timestamp
            ) AS latest_timestamp
        FROM vehicle_stats
        FULL OUTER JOIN event_stats USING (corridor_id)
        ORDER BY corridor_id ASC
        """
    )

    with engine.begin() as conn:
        df = pd.read_sql(q, conn, params=params)

    if df.empty:
        return df

    df["avg_speed_kmh"] = df["avg_speed_kmh"].astype(float)
    df["active_vehicles"] = df["active_vehicles"].astype(int)
    df["event_count"] = df["event_count"].astype(int)
    df["events_per_min"] = df["event_count"].astype(float) / max(1, window_minutes)
    missing_rollup = (df["events_per_min"] <= 0) & (df["active_vehicles"] > 0)
    if missing_rollup.any():
        df.loc[missing_rollup, "events_per_min"] = (
            df.loc[missing_rollup, "active_vehicles"].astype(float)
            / max(1, min(window_minutes, 5))
        )
    df["latest_timestamp"] = pd.to_datetime(df["latest_timestamp"], utc=True)
    return df


def fetch_latest_event_timestamp(
    engine: Engine,
    *,
    city: str,
    corridor_id: str | None,
    reference_time: datetime | None = None,
) -> datetime | None:
    where_corridor, corridor_params = _corridor_filter(corridor_id)
    vehicle_time_filter = ""
    rollup_time_filter = ""
    params = {"city": city, **corridor_params}
    if reference_time is not None:
        vehicle_time_filter = "AND timestamp <= :reference_time"
        rollup_time_filter = "AND latest_timestamp <= :reference_time"
        params["reference_time"] = reference_time

    q = text(
        f"""
        WITH latest_vehicle AS (
            SELECT MAX(timestamp) AS ts
            FROM traffic_vehicle_latest
            WHERE city = :city {where_corridor} {vehicle_time_filter}
        ),
        latest_rollup AS (
            SELECT MAX(latest_timestamp) AS ts
            FROM traffic_minute_rollups
            WHERE city = :city {where_corridor} {rollup_time_filter}
        )
        SELECT COALESCE(
          GREATEST(latest_vehicle.ts, latest_rollup.ts),
          latest_vehicle.ts,
          latest_rollup.ts
        ) AS latest_timestamp
        FROM latest_vehicle CROSS JOIN latest_rollup
        """
    )

    with engine.begin() as conn:
        row = conn.execute(q, params).mappings().first()

    latest = row["latest_timestamp"] if row else None
    if latest is None:
        return None
    return pd.to_datetime(latest, utc=True).to_pydatetime()
