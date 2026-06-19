from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pandas as pd
from sqlalchemy.engine import Engine

from traffic_system.processing.metrics import (
    LiveMetrics,
    congestion_index,
    congestion_label,
    fetch_corridor_summary,
    fetch_latest_event_timestamp,
    fetch_live_metrics,
    fetch_minute_rollup,
    fetch_recent_points,
)


@dataclass(frozen=True)
class DashboardData:
    latest_timestamp: datetime | None
    live: LiveMetrics
    rollup: pd.DataFrame
    points: pd.DataFrame
    recent: pd.DataFrame
    summary: pd.DataFrame
    historical_mode: bool


def _rollup_from_points(points: pd.DataFrame, *, free_flow_speed_kmh: float) -> pd.DataFrame:
    if points.empty or "timestamp" not in points.columns:
        return pd.DataFrame()
    df = points.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df = df.dropna(subset=["timestamp"])
    if df.empty:
        return pd.DataFrame()
    df["minute"] = df["timestamp"].dt.floor("min")
    grouped = (
        df.groupby("minute", as_index=False)
        .agg(
            avg_speed_kmh=("speed_kmh", "mean"),
            active_vehicles=("vehicle_id", "nunique"),
            event_count=("vehicle_id", "count"),
        )
        .sort_values("minute")
    )
    grouped["events_per_min"] = grouped["event_count"].astype(float)
    grouped["congestion_index"] = grouped["avg_speed_kmh"].map(
        lambda speed: congestion_index(float(speed), float(free_flow_speed_kmh))
    )
    grouped["congestion_level"] = grouped["congestion_index"].map(congestion_label)
    return grouped


def _summary_from_points(points: pd.DataFrame) -> pd.DataFrame:
    if points.empty or "corridor_id" not in points.columns:
        return pd.DataFrame()
    grouped = (
        points.groupby("corridor_id", as_index=False)
        .agg(
            avg_speed_kmh=("speed_kmh", "mean"),
            active_vehicles=("vehicle_id", "nunique"),
            event_count=("vehicle_id", "count"),
            latest_timestamp=("timestamp", "max"),
        )
        .sort_values("corridor_id")
    )
    grouped["events_per_min"] = grouped["event_count"].astype(float)
    grouped["latest_timestamp"] = pd.to_datetime(grouped["latest_timestamp"], utc=True)
    return grouped


def load_dashboard_data(
    *,
    engine: Engine,
    city: str,
    corridor_id: str | None,
    live_window: int,
    since_minutes: int,
    free_flow_speed_kmh: float,
    reference_time: datetime | None = None,
) -> DashboardData:
    """Load all dashboard datasets with a historical fallback when live data is empty."""
    latest_timestamp = fetch_latest_event_timestamp(
        engine, city=city, corridor_id=corridor_id, reference_time=reference_time
    )
    live = fetch_live_metrics(
        engine,
        city=city,
        corridor_id=corridor_id,
        window_minutes=live_window,
        free_flow_speed_kmh=free_flow_speed_kmh,
        reference_time=reference_time,
    )
    rollup = fetch_minute_rollup(
        engine,
        city=city,
        corridor_id=corridor_id,
        since_minutes=since_minutes,
        free_flow_speed_kmh=free_flow_speed_kmh,
        reference_time=reference_time,
    )
    points = fetch_recent_points(
        engine,
        city=city,
        corridor_id=corridor_id,
        minutes=min(30, since_minutes),
        limit=10_000,
        reference_time=reference_time,
    )
    recent = fetch_recent_points(
        engine,
        city=city,
        corridor_id=corridor_id,
        minutes=min(10, since_minutes),
        limit=80,
        reference_time=reference_time,
    )
    summary = fetch_corridor_summary(
        engine,
        city=city,
        window_minutes=max(live_window, 5),
        reference_time=reference_time,
    )

    historical_mode = False
    if latest_timestamp is not None:
        if live.active_vehicles == 0:
            live = fetch_live_metrics(
                engine,
                city=city,
                corridor_id=corridor_id,
                window_minutes=live_window,
                free_flow_speed_kmh=free_flow_speed_kmh,
                reference_time=latest_timestamp,
            )
            historical_mode = True
        if rollup.empty:
            rollup = fetch_minute_rollup(
                engine,
                city=city,
                corridor_id=corridor_id,
                since_minutes=since_minutes,
                free_flow_speed_kmh=free_flow_speed_kmh,
                reference_time=latest_timestamp,
            )
            historical_mode = True
        if points.empty:
            points = fetch_recent_points(
                engine,
                city=city,
                corridor_id=corridor_id,
                minutes=min(30, since_minutes),
                limit=10_000,
                reference_time=latest_timestamp,
            )
            historical_mode = True
        if recent.empty:
            recent = fetch_recent_points(
                engine,
                city=city,
                corridor_id=corridor_id,
                minutes=min(10, since_minutes),
                limit=80,
                reference_time=latest_timestamp,
            )
            historical_mode = True
        if summary.empty:
            summary = fetch_corridor_summary(
                engine,
                city=city,
                window_minutes=max(live_window, 5),
                reference_time=latest_timestamp,
            )
            historical_mode = True

    if rollup.empty and not points.empty:
        rollup = _rollup_from_points(points, free_flow_speed_kmh=free_flow_speed_kmh)
    if summary.empty and not points.empty:
        summary = _summary_from_points(points)

    return DashboardData(
        latest_timestamp=latest_timestamp,
        live=live,
        rollup=rollup,
        points=points,
        recent=recent,
        summary=summary,
        historical_mode=historical_mode,
    )
