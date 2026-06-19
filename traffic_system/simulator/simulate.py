from __future__ import annotations

import math
import os
import random
import time
import logging
from bisect import bisect_left
from dataclasses import dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from traffic_system.config.settings import get_settings
from traffic_system.database.db import get_engine
from traffic_system.database.ingestion import flush_traffic_batch
from traffic_system.database.schema import (
    metadata,
    traffic_events_table,
    traffic_minute_rollups_table,
    traffic_vehicle_latest_table,
)
from traffic_system.logging_config import setup_logging
from traffic_system.simulator.rabat_corridors import Corridor, rabat_corridors


LOGGER = logging.getLogger(__name__)
_MAX_FLUSH_RETRIES = 5
_MAX_BACKLOG_MULTIPLIER = 8


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _resolve_timezone(timezone_name: str) -> ZoneInfo | None:
    try:
        return ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError:
        LOGGER.warning("Timezone %s unavailable; falling back to UTC+1", timezone_name)
        return None


def _local_hour(timestamp: datetime, timezone_info: ZoneInfo | None) -> int:
    if timezone_info is not None:
        return timestamp.astimezone(timezone_info).hour
    return (timestamp.hour + 1) % 24


def _clamp(x: float, lo: float, hi: float) -> float:
    return lo if x < lo else hi if x > hi else x


@dataclass(frozen=True)
class CorridorScenario:
    demand_weight: float
    base_pressure: float
    morning_pressure: float
    evening_pressure: float
    bottleneck_start: float
    bottleneck_end: float
    bottleneck_pressure: float


_SCENARIOS: dict[str, CorridorScenario] = {
    "RABAT_AGDAL_HASSAN": CorridorScenario(
        demand_weight=1.25,
        base_pressure=0.10,
        morning_pressure=0.18,
        evening_pressure=0.14,
        bottleneck_start=0.48,
        bottleneck_end=0.76,
        bottleneck_pressure=0.16,
    ),
    "RABAT_HAY_RIAD_SOUISSI": CorridorScenario(
        demand_weight=1.00,
        base_pressure=0.07,
        morning_pressure=0.12,
        evening_pressure=0.18,
        bottleneck_start=0.34,
        bottleneck_end=0.52,
        bottleneck_pressure=0.10,
    ),
    "RABAT_OCEAN_MEDINA": CorridorScenario(
        demand_weight=0.90,
        base_pressure=0.08,
        morning_pressure=0.10,
        evening_pressure=0.13,
        bottleneck_start=0.60,
        bottleneck_end=0.82,
        bottleneck_pressure=0.09,
    ),
    "RABAT_YACOUB_EL_MANSOUR_CENTER": CorridorScenario(
        demand_weight=1.15,
        base_pressure=0.13,
        morning_pressure=0.20,
        evening_pressure=0.17,
        bottleneck_start=0.55,
        bottleneck_end=0.84,
        bottleneck_pressure=0.18,
    ),
}


def _scenario(corridor_id: str) -> CorridorScenario:
    return _SCENARIOS.get(
        corridor_id,
        CorridorScenario(
            demand_weight=1.0,
            base_pressure=0.08,
            morning_pressure=0.12,
            evening_pressure=0.12,
            bottleneck_start=0.45,
            bottleneck_end=0.70,
            bottleneck_pressure=0.10,
        ),
    )


def _distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    x = (lon2 - lon1) * math.cos((lat1 + lat2) / 2)
    y = lat2 - lat1
    return math.sqrt(x * x + y * y) * 6_371_000


@dataclass(frozen=True)
class CorridorGeometry:
    corridor: Corridor
    cumulative_m: tuple[float, ...]
    length_m: float


def _build_geometry(corridor: Corridor) -> CorridorGeometry:
    cumulative = [0.0]
    for i in range(1, len(corridor.polyline)):
        cumulative.append(
            cumulative[-1] + _distance_m(corridor.polyline[i - 1], corridor.polyline[i])
        )
    return CorridorGeometry(
        corridor=corridor,
        cumulative_m=tuple(cumulative),
        length_m=max(cumulative[-1], 1.0),
    )


def _point_at_progress(geometry: CorridorGeometry, progress: float) -> tuple[float, float]:
    progress = _clamp(progress, 0.0, 1.0)
    target_m = progress * geometry.length_m

    cumulative = geometry.cumulative_m
    polyline = geometry.corridor.polyline
    i = bisect_left(cumulative, target_m, lo=1)
    if i >= len(cumulative):
        return polyline[-1]

    segment_start = cumulative[i - 1]
    segment_len = max(cumulative[i] - segment_start, 1.0)
    t = (target_m - segment_start) / segment_len
    lat1, lon1 = polyline[i - 1]
    lat2, lon2 = polyline[i]
    return (lat1 + t * (lat2 - lat1), lon1 + t * (lon2 - lon1))


def _traffic_pressure(
    *,
    corridor_id: str,
    local_hour: int,
    progress: float,
    timestamp: datetime,
) -> float:
    scenario = _scenario(corridor_id)
    pressure = scenario.base_pressure

    if 8 <= local_hour < 10:
        pressure += scenario.morning_pressure
    elif 17 <= local_hour < 20:
        pressure += scenario.evening_pressure
    elif 12 <= local_hour < 14:
        pressure += 0.08
    elif 22 <= local_hour or local_hour < 6:
        pressure -= 0.16

    if scenario.bottleneck_start <= progress <= scenario.bottleneck_end:
        pressure += scenario.bottleneck_pressure

    # Incident recurrent et controle: petites vagues de ralentissement, pas aleatoire pur.
    phase = ((local_hour * 60 + timestamp.minute) // 12) % 6
    if corridor_id == "RABAT_YACOUB_EL_MANSOUR_CENTER" and phase == 2:
        pressure += 0.10
    if corridor_id == "RABAT_AGDAL_HASSAN" and phase == 4:
        pressure += 0.08

    return _clamp(pressure, -0.18, 0.72)


@dataclass
class Vehicle:
    vehicle_id: str
    geometry: CorridorGeometry
    progress: float
    direction: int
    speed_factor: float
    last_speed_kmh: float
    last_update_monotonic: float
    events_seen: int = 0


def _choose_geometry(
    rng: random.Random, geometries: list[CorridorGeometry]
) -> CorridorGeometry:
    weights = [_scenario(g.corridor.corridor_id).demand_weight for g in geometries]
    return rng.choices(geometries, weights=weights, k=1)[0]


def _build_vehicles(
    *,
    rng: random.Random,
    geometries: list[CorridorGeometry],
    vehicle_count: int,
    start_index: int = 0,
    vehicle_prefix: str = "RABAT",
) -> list[Vehicle]:
    now = time.monotonic()
    vehicles: list[Vehicle] = []

    for offset in range(vehicle_count):
        vehicle_number = start_index + offset
        geometry = _choose_geometry(rng, geometries)
        progress = rng.random()
        direction = 1 if rng.random() >= 0.5 else -1
        speed_factor = rng.uniform(0.92, 1.08)
        vehicles.append(
            Vehicle(
                vehicle_id=f"{vehicle_prefix}-{vehicle_number:07d}",
                geometry=geometry,
                progress=progress,
                direction=direction,
                speed_factor=speed_factor,
                last_speed_kmh=geometry.corridor.free_flow_speed_kmh * 0.75,
                last_update_monotonic=now - rng.uniform(0.5, 45.0),
            )
        )

    return vehicles


def _target_speed_kmh(
    *,
    rng: random.Random,
    vehicle: Vehicle,
    timestamp: datetime,
    local_hour: int,
) -> float:
    corridor = vehicle.geometry.corridor
    pressure = _traffic_pressure(
        corridor_id=corridor.corridor_id,
        local_hour=local_hour,
        progress=vehicle.progress,
        timestamp=timestamp,
    )

    target = corridor.free_flow_speed_kmh * (1.0 - pressure) * vehicle.speed_factor

    # Bruit faible: il donne de la vie sans rendre le scenario incoherent.
    target += rng.gauss(0.0, 1.0)

    # Stop-and-go controle dans les zones de pression, au lieu de sauts aleatoires.
    scenario = _scenario(corridor.corridor_id)
    in_bottleneck = scenario.bottleneck_start <= vehicle.progress <= scenario.bottleneck_end
    if in_bottleneck and (vehicle.events_seen + timestamp.minute) % 19 == 0:
        target *= 0.72

    target = _clamp(target, 4.0, max(22.0, corridor.free_flow_speed_kmh * 1.15))
    return (vehicle.last_speed_kmh * 0.68) + (target * 0.32)


def _advance_vehicle(
    *,
    rng: random.Random,
    vehicle: Vehicle,
    geometries: list[CorridorGeometry],
    timestamp: datetime,
    now_monotonic: float,
    local_hour: int,
) -> tuple[float, float, float]:
    dt = _clamp(now_monotonic - vehicle.last_update_monotonic, 0.5, 120.0)
    speed = _target_speed_kmh(
        rng=rng, vehicle=vehicle, timestamp=timestamp, local_hour=local_hour
    )

    delta_progress = ((speed / 3.6) * dt) / vehicle.geometry.length_m
    vehicle.progress += vehicle.direction * delta_progress

    bounced = False
    if vehicle.progress > 1.0:
        vehicle.progress = 2.0 - vehicle.progress
        vehicle.direction = -1
        bounced = True
    elif vehicle.progress < 0.0:
        vehicle.progress = -vehicle.progress
        vehicle.direction = 1
        bounced = True

    vehicle.progress = _clamp(vehicle.progress, 0.0, 1.0)

    # Changement d'itineraire seulement en fin de corridor, comme une vraie mission.
    if bounced and rng.random() < 0.22:
        vehicle.geometry = _choose_geometry(rng, geometries)
        vehicle.progress = 0.0 if vehicle.direction == 1 else 1.0
        speed = vehicle.geometry.corridor.free_flow_speed_kmh * 0.55

    vehicle.last_speed_kmh = speed
    vehicle.last_update_monotonic = now_monotonic
    vehicle.events_seen += 1

    lat, lon = _point_at_progress(vehicle.geometry, vehicle.progress)
    return lat, lon, speed


def _log_startup(settings, corridors: list[Corridor]) -> None:
    LOGGER.info(
        "Traffic simulator starting city=%s corridors=%s vehicle_limit=%s "
        "initial_vehicles=%s growth=%s/s min_rate=%s/s batch_size=%s tick_ms=%s "
        "seed=%s timezone=%s ramp_seconds=%s",
        settings.city,
        len(corridors),
        settings.simulator_vehicle_count or "unlimited",
        settings.simulator_initial_vehicles,
        settings.simulator_vehicle_growth_per_second,
        settings.simulator_events_per_second,
        settings.simulator_batch_size,
        settings.simulator_tick_ms,
        settings.simulator_random_seed,
        settings.simulator_timezone,
        settings.simulator_ramp_seconds,
    )


def _flush_batch(engine, batch: list[dict]) -> int:
    return flush_traffic_batch(engine, batch)


def _flush_with_retry(engine, batch: list[dict]) -> int:
    if not batch:
        return 0
    for attempt in range(1, _MAX_FLUSH_RETRIES + 1):
        try:
            return _flush_batch(engine, batch)
        except Exception:
            if attempt >= _MAX_FLUSH_RETRIES:
                raise
            sleep_seconds = min(10.0, 0.25 * (2 ** (attempt - 1)))
            LOGGER.exception(
                "Batch flush failed; retrying attempt=%s sleep=%.2fs backlog=%s",
                attempt,
                sleep_seconds,
                len(batch),
            )
            time.sleep(sleep_seconds)
    return 0


def _prepare_database(engine) -> None:
    # Allow disabling automatic DB schema creation to avoid unintended reinitialisation.
    if os.getenv("DISABLE_DB_INIT", "").lower() in ("1", "true", "yes", "y"):
        LOGGER.info("Database initialization skipped (DISABLE_DB_INIT set)")
        return
    meta = metadata()
    traffic_events_table(meta)
    traffic_vehicle_latest_table(meta)
    traffic_minute_rollups_table(meta)
    meta.create_all(engine)


def _safe_database_url(database_url: str) -> str:
    try:
        return make_url(database_url).render_as_string(hide_password=True)
    except Exception:
        return "<DATABASE_URL invalide>"


def _log_database_error(database_url: str, exc: SQLAlchemyError) -> None:
    LOGGER.exception(
        "PostgreSQL unavailable database_url=%s error=%s",
        _safe_database_url(database_url),
        exc,
    )


def _log_status(
    *,
    timestamp: datetime,
    events_inserted: int,
    batches_inserted: int,
    vehicle_count: int,
    last_vehicle: Vehicle,
    last_speed_kmh: float,
) -> None:
    LOGGER.info(
        "Simulation status ts=%s events=%s batches=%s vehicles=%s vehicle=%s corridor=%s "
        "progress=%.2f speed_kmh=%.1f",
        timestamp.isoformat(timespec="seconds"),
        events_inserted,
        batches_inserted,
        vehicle_count,
        last_vehicle.vehicle_id,
        last_vehicle.geometry.corridor.corridor_id,
        last_vehicle.progress,
        last_speed_kmh,
    )


def _build_event(
    *,
    rng: random.Random,
    vehicles: list[Vehicle],
    geometries: list[CorridorGeometry],
    city: str,
    timestamp: datetime,
    now_monotonic: float,
    local_hour: int,
) -> tuple[dict, Vehicle, float]:
    vehicle = vehicles[rng.randrange(len(vehicles))]
    return _build_event_for_vehicle(
        rng=rng,
        vehicle=vehicle,
        geometries=geometries,
        city=city,
        timestamp=timestamp,
        now_monotonic=now_monotonic,
        local_hour=local_hour,
    )


def _build_event_for_vehicle(
    *,
    rng: random.Random,
    vehicle: Vehicle,
    geometries: list[CorridorGeometry],
    city: str,
    timestamp: datetime,
    now_monotonic: float,
    local_hour: int,
) -> tuple[dict, Vehicle, float]:
    lat, lon, speed = _advance_vehicle(
        rng=rng,
        vehicle=vehicle,
        geometries=geometries,
        timestamp=timestamp,
        now_monotonic=now_monotonic,
        local_hour=local_hour,
    )
    corridor = vehicle.geometry.corridor
    return (
        {
            "vehicle_id": vehicle.vehicle_id,
            "timestamp": timestamp,
            "city": city,
            "corridor_id": corridor.corridor_id,
            "lat": float(lat),
            "lon": float(lon),
            "speed_kmh": float(speed),
        },
        vehicle,
        speed,
    )


def _target_vehicle_count(
    *,
    elapsed_seconds: float,
    initial_count: int,
    growth_per_second: float,
    vehicle_limit: int,
) -> int:
    desired = initial_count + int(elapsed_seconds * max(0.0, growth_per_second))
    if vehicle_limit > 0:
        desired = min(vehicle_limit, desired)
    return max(1, desired)


def _spawn_missing_vehicles(
    *,
    rng: random.Random,
    vehicles: list[Vehicle],
    geometries: list[CorridorGeometry],
    desired_count: int,
    next_vehicle_index: int,
    vehicle_prefix: str = "RABAT",
) -> tuple[list[Vehicle], int]:
    missing = max(0, desired_count - len(vehicles))
    if missing <= 0:
        return [], next_vehicle_index
    new_vehicles = _build_vehicles(
        rng=rng,
        geometries=geometries,
        vehicle_count=missing,
        start_index=next_vehicle_index,
        vehicle_prefix=vehicle_prefix,
    )
    vehicles.extend(new_vehicles)
    return new_vehicles, next_vehicle_index + missing


def run() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)
    corridors = rabat_corridors()
    if not corridors:
        LOGGER.error("No corridors configured; simulator cannot start")
        return
    timezone_info = _resolve_timezone(settings.simulator_timezone)
    geometries = [_build_geometry(corridor) for corridor in corridors]
    rng = random.Random(settings.simulator_random_seed)
    vehicle_limit = max(0, int(settings.simulator_vehicle_count))
    initial_vehicle_count = max(1, int(settings.simulator_initial_vehicles))
    if vehicle_limit > 0:
        initial_vehicle_count = min(initial_vehicle_count, vehicle_limit)
    session_id = os.environ.get("SIM_RUN_ID", "").strip()
    vehicle_prefix = f"RABAT-{session_id}" if session_id else "RABAT"

    vehicles = _build_vehicles(
        rng=rng,
        geometries=geometries,
        vehicle_count=initial_vehicle_count,
        vehicle_prefix=vehicle_prefix,
    )
    next_vehicle_index = len(vehicles)

    batch: list[dict] = []
    batch_size = max(1, settings.simulator_batch_size)
    final_target_rate = max(0.1, settings.simulator_events_per_second)
    tick_seconds = max(0.01, settings.simulator_tick_ms / 1000.0)

    # Ramp configuration: number of seconds to linearly increase rate from 0 to final_target_rate.
    ramp_seconds = max(0, int(settings.simulator_ramp_seconds))

    # Start time for ramping
    start_monotonic = time.monotonic()
    max_backlog = max(batch_size, batch_size * _MAX_BACKLOG_MULTIPLIER)

    events_inserted = 0
    batches_inserted = 0
    last_status_at = time.monotonic()
    status_interval_seconds = 15.0
    last_vehicle = vehicles[0]
    last_speed = last_vehicle.last_speed_kmh

    _log_startup(settings, corridors)

    engine = None
    try:
        engine = get_engine(settings.database_url)
        _prepare_database(engine)
        LOGGER.info("PostgreSQL connection ready")

        while True:
            ts = _now_utc()
            now_monotonic = time.monotonic()
            local_hour = _local_hour(ts, timezone_info)
            elapsed_since_start = max(0.0, now_monotonic - start_monotonic)
            desired_vehicle_count = _target_vehicle_count(
                elapsed_seconds=elapsed_since_start,
                initial_count=initial_vehicle_count,
                growth_per_second=settings.simulator_vehicle_growth_per_second,
                vehicle_limit=vehicle_limit,
            )
            new_vehicles, next_vehicle_index = _spawn_missing_vehicles(
                rng=rng,
                vehicles=vehicles,
                geometries=geometries,
                desired_count=desired_vehicle_count,
                next_vehicle_index=next_vehicle_index,
                vehicle_prefix=vehicle_prefix,
            )

            for vehicle in new_vehicles:
                event, last_vehicle, last_speed = _build_event_for_vehicle(
                    rng=rng,
                    vehicle=vehicle,
                    geometries=geometries,
                    city=settings.city,
                    timestamp=ts,
                    now_monotonic=now_monotonic,
                    local_hour=local_hour,
                )
                batch.append(event)

            # compute current target rate according to ramp
            if ramp_seconds > 0:
                ramp_factor = min(1.0, elapsed_since_start / float(ramp_seconds))
            else:
                ramp_factor = 1.0

            target_rate = max(final_target_rate * ramp_factor, float(len(vehicles)))
            events_per_tick = max(1, int(target_rate * tick_seconds))

            for _ in range(events_per_tick):
                event, last_vehicle, last_speed = _build_event(
                    rng=rng,
                    vehicles=vehicles,
                    geometries=geometries,
                    city=settings.city,
                    timestamp=ts,
                    now_monotonic=now_monotonic,
                    local_hour=local_hour,
                )
                batch.append(event)
                if len(batch) >= batch_size:
                    events_inserted += _flush_with_retry(engine, batch)
                    batches_inserted += 1
                if len(batch) > max_backlog:
                    LOGGER.warning("Backlog exceeded safety limit; forcing flush size=%s", len(batch))
                    events_inserted += _flush_with_retry(engine, batch)
                    batches_inserted += 1

            if batch:
                flushed = _flush_with_retry(engine, batch)
                if flushed:
                    events_inserted += flushed
                    batches_inserted += 1

            if now_monotonic - last_status_at >= status_interval_seconds:
                _log_status(
                    timestamp=ts,
                    events_inserted=events_inserted,
                    batches_inserted=batches_inserted,
                    vehicle_count=len(vehicles),
                    last_vehicle=last_vehicle,
                    last_speed_kmh=last_speed,
                )
                last_status_at = now_monotonic

            elapsed = time.monotonic() - now_monotonic
            if elapsed > tick_seconds * 2:
                LOGGER.warning(
                    "Simulation tick lag elapsed=%.3fs target=%.3fs generated=%s",
                    elapsed,
                    tick_seconds,
                    events_per_tick,
                )
            time.sleep(max(0.0, tick_seconds - elapsed))
    except KeyboardInterrupt:
        LOGGER.info("Shutdown requested; flushing remaining events")
        try:
            remaining = (
                _flush_with_retry(engine, batch)
                if engine is not None
                else 0
            )
            events_inserted += remaining
            LOGGER.info("Simulation stopped cleanly events_inserted=%s", events_inserted)
        except SQLAlchemyError as exc:
            LOGGER.exception("Could not flush final batch: %s", exc)
    except SQLAlchemyError as exc:
        _log_database_error(settings.database_url, exc)
        return
    except Exception:
        LOGGER.exception("Unexpected simulator failure")
        raise


if __name__ == "__main__":
    run()
