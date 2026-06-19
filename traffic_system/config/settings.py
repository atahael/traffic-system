from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from sqlalchemy.engine import make_url


@dataclass(frozen=True)
class Settings:
    database_url: str
    city: str = "Rabat"

    simulator_vehicle_count: int = 10_000
    simulator_initial_vehicles: int = 2
    simulator_vehicle_growth_per_second: float = 3.0
    simulator_events_per_second: float = 30.0
    simulator_batch_size: int = 2_000
    simulator_random_seed: int = 2026
    simulator_timezone: str = "Africa/Casablanca"
    simulator_tick_ms: int = 100
    simulator_ramp_seconds: int = 0

    dashboard_refresh_ms: int = 1000
    live_window_minutes: int = 5
    log_level: str = "INFO"


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} doit etre un entier, valeur recue: {value!r}") from exc


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(
            f"{name} doit etre un nombre, valeur recue: {value!r}"
        ) from exc


def _env_str(name: str, default: str) -> str:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip()


def _bounded_int(name: str, default: int, *, min_value: int, max_value: int) -> int:
    return max(min_value, min(max_value, _env_int(name, default)))


def _bounded_float(
    name: str, default: float, *, min_value: float, max_value: float
) -> float:
    return max(min_value, min(max_value, _env_float(name, default)))


def _validate_database_url(database_url: str) -> str:
    try:
        parsed = make_url(database_url)
    except Exception as exc:
        raise ValueError("DATABASE_URL invalide.") from exc
    if not parsed.drivername.startswith("postgresql"):
        raise ValueError("DATABASE_URL doit utiliser PostgreSQL.")
    return database_url


def get_settings() -> Settings:
    # Charge .env s'il existe (facultatif).
    load_dotenv(override=False)

    database_url = _validate_database_url(
        _env_str(
            "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/traffic_db"
        )
    )
    city = _env_str("CITY", "Rabat")

    return Settings(
        database_url=database_url,
        city=city,
        simulator_vehicle_count=_bounded_int(
            "SIM_VEHICLE_COUNT", 10_000, min_value=1, max_value=2_147_483_647
        ),
        simulator_initial_vehicles=_bounded_int(
            "SIM_INITIAL_VEHICLES", 2, min_value=1, max_value=1_000_000
        ),
        simulator_vehicle_growth_per_second=_bounded_float(
            "SIM_VEHICLE_GROWTH_PER_SECOND",
            3.0,
            min_value=0.0,
            max_value=10_000.0,
        ),
        simulator_events_per_second=_bounded_float(
            "SIM_EVENTS_PER_SECOND", 30.0, min_value=0.1, max_value=100_000.0
        ),
        simulator_batch_size=_bounded_int(
            "SIM_BATCH_SIZE", 2_000, min_value=1, max_value=50_000
        ),
        simulator_random_seed=_env_int("SIM_RANDOM_SEED", 2026),
        simulator_timezone=_env_str("SIM_TIMEZONE", "Africa/Casablanca"),
        simulator_tick_ms=_bounded_int("SIM_TICK_MS", 100, min_value=10, max_value=5000),
        simulator_ramp_seconds=_bounded_int(
            "SIM_RAMP_SECONDS", 0, min_value=0, max_value=600
        ),
        dashboard_refresh_ms=_bounded_int(
            "DASH_REFRESH_MS", 1000, min_value=500, max_value=60000
        ),
        live_window_minutes=_bounded_int(
            "LIVE_WINDOW_MINUTES", 5, min_value=1, max_value=1440
        ),
        log_level=_env_str("LOG_LEVEL", "INFO").upper(),
    )
