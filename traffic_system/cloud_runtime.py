"""Run the real Streamlit app with an optional isolated, temporary PostgreSQL.

The embedded database is a demonstration dataset, never durable storage. An
explicit DATABASE_URL keeps the ordinary external PostgreSQL deployment path.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

import psycopg2
from sqlalchemy import text

LOGGER = logging.getLogger(__name__)
STOP = threading.Event()
ROOT = Path(__file__).resolve().parents[1]


def _postgres_binary(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidates = sorted(Path("/usr/lib/postgresql").glob(f"*/bin/{name}"))
    if not candidates:
        raise RuntimeError(f"PostgreSQL executable not found: {name}")
    return str(candidates[-1])


def _terminate(process: subprocess.Popen | None, timeout: float = 8) -> None:
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=3)


def _start_embedded_database(runtime_dir: Path) -> tuple[subprocess.Popen, str]:
    data_dir = runtime_dir / "postgres"
    subprocess.run(
        [
            _postgres_binary("initdb"), "-D", str(data_dir), "-U", "mourchid",
            "--auth=trust", "--encoding=UTF8", "--no-locale",
        ],
        check=True, stdout=subprocess.DEVNULL, timeout=60,
    )
    # Only the app's own container can reach this loopback-only demo database.
    port = int(os.environ.get("TRAFFIC_POSTGRES_PORT", "55432"))
    command = [
        _postgres_binary("postgres"), "-D", str(data_dir), "-h", "127.0.0.1",
        "-p", str(port), "-k", str(runtime_dir),
        "-c", "shared_buffers=32MB", "-c", "max_connections=40",
        "-c", "max_wal_size=64MB", "-c", "min_wal_size=32MB",
        "-c", "log_min_messages=warning",
    ]
    process = subprocess.Popen(command)
    url = f"postgresql://mourchid@127.0.0.1:{port}/postgres"
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline and not STOP.is_set():
        if process.poll() is not None:
            raise RuntimeError("The temporary PostgreSQL process exited during startup")
        try:
            with psycopg2.connect(url, connect_timeout=2):
                return process, url
        except psycopg2.OperationalError:
            STOP.wait(0.2)
    _terminate(process)
    raise RuntimeError("The temporary PostgreSQL database did not become ready")


def _streamlit_command() -> list[str]:
    command = [
        sys.executable, "-m", "streamlit", "run",
        str(ROOT / "traffic_system/dashboard/app.py"),
        "--server.address=0.0.0.0",
        f"--server.port={int(os.environ.get('PORT', '8501'))}",
        "--server.headless=true", "--server.fileWatcherType=none",
        "--browser.gatherUsageStats=false",
    ]
    hostname = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL")
    if hostname:
        command.append(f"--browser.serverAddress={hostname}")
    return command


def _prune_demo_history() -> None:
    from traffic_system.database.db import get_engine

    with get_engine(os.environ["DATABASE_URL"]).begin() as connection:
        # Keep the demo bounded while visitors leave the simulator running.
        for table, timestamp_column in (
            ("traffic_events", "timestamp"),
            ("traffic_vehicle_latest", "timestamp"),
            ("traffic_minute_rollups", "minute"),
        ):
            connection.execute(text(
                f"DELETE FROM {table} WHERE {timestamp_column} < "
                "CURRENT_TIMESTAMP - INTERVAL '10 minutes'"
            ))


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    STOP.clear()
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, lambda *_: STOP.set())

    runtime_dir = Path(tempfile.mkdtemp(prefix="mourchid-"))
    os.environ["TRAFFIC_RUN_DIR"] = str(runtime_dir / "run-logs")
    postgres_process = None
    streamlit_process = None
    embedded = not bool(os.environ.get("DATABASE_URL", "").strip())
    try:
        if embedded:
            postgres_process, database_url = _start_embedded_database(runtime_dir)
            os.environ["DATABASE_URL"] = database_url
            os.environ["TRAFFIC_DEMO_EPHEMERAL"] = "1"
            # Retain the growing-fleet behavior without unbounded cloud load.
            os.environ.setdefault("SIM_VEHICLE_COUNT", "200")
            os.environ.setdefault("DASH_REFRESH_MS", "3000")
        from traffic_system.database.bootstrap import main as bootstrap

        bootstrap()
        streamlit_process = subprocess.Popen(_streamlit_command(), cwd=ROOT)
        LOGGER.info("Mourchid dashboard started; temporary_database=%s", embedded)
        last_pruned = time.monotonic()
        while not STOP.wait(0.5):
            if streamlit_process.poll() is not None:
                return streamlit_process.returncode or 0
            if postgres_process is not None and postgres_process.poll() is not None:
                raise RuntimeError("The temporary PostgreSQL process stopped")
            if embedded and time.monotonic() - last_pruned >= 30:
                _prune_demo_history()
                last_pruned = time.monotonic()
        return 0
    finally:
        from traffic_system.dashboard.simulation_control import stop_simulation

        # Stop the simulator while its owning Streamlit process can reap it.
        stop_simulation()
        _terminate(streamlit_process)
        _terminate(postgres_process)


if __name__ == "__main__":
    raise SystemExit(main())
