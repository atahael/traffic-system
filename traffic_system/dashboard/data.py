from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import pandas as pd
from sqlalchemy.engine import Engine

from traffic_system.processing.metrics import (
    LiveMetrics,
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

    return DashboardData(
        latest_timestamp=latest_timestamp,
        live=live,
        rollup=rollup,
        points=points,
        recent=recent,
        summary=summary,
        historical_mode=historical_mode,
    )
