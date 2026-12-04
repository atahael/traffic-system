from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from traffic_system.config.settings import get_settings
from traffic_system.database.db import get_engine


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = Path(os.environ.get("TRAFFIC_RUN_DIR", str(PROJECT_ROOT / "run-logs")))
PID_FILE = RUN_DIR / "traffic-simulator.pid"
LOG_FILE = RUN_DIR / "traffic-simulator.log"


@dataclass(frozen=True)
class SimulationStatus:
    running: bool
    label: str
    pid: int | None = None
    detail: str = ""


def _read_pid() -> int | None:
    try:
        value = PID_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _write_pid(pid: int) -> None:
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(pid), encoding="utf-8")


def _clear_pid() -> None:
    try:
        PID_FILE.unlink()
    except FileNotFoundError:
        pass
    except OSError:
        try:
            PID_FILE.write_text("", encoding="utf-8")
        except OSError:
            pass


def _pid_running(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            handle = kernel32.OpenProcess(0x00100000 | 0x1000, False, int(pid))
            if not handle:
                return False
            try:
                return kernel32.WaitForSingleObject(handle, 0) == 0x00000102
            finally:
                kernel32.CloseHandle(handle)
        except Exception:
            return False
    try:
        # A terminated child can remain a zombie until Streamlit reaps it.
        # kill(pid, 0) alone incorrectly reports that child as still running.
        try:
            waited_pid, _ = os.waitpid(pid, os.WNOHANG)
            if waited_pid == pid:
                return False
        except ChildProcessError:
            pass
        stat_file = Path(f"/proc/{pid}/stat")
        if stat_file.exists():
            state = stat_file.read_text().rsplit(")", 1)[1].strip().split()[0]
            if state == "Z":
                return False
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def _wait_stopped(pid: int, timeout_seconds: float = 8.0) -> bool:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if not _pid_running(pid):
            return True
        time.sleep(0.2)
    return not _pid_running(pid)


def get_simulation_status() -> SimulationStatus:
    pid = _read_pid()
    if pid is None:
        return SimulationStatus(False, "Simulation arrêtée")
    if _pid_running(pid):
        return SimulationStatus(True, "Simulation en cours", pid=pid)
    _clear_pid()
    return SimulationStatus(False, "Simulation arrêtée")


def start_simulation() -> SimulationStatus:
    status = get_simulation_status()
    if status.running:
        return status

    RUN_DIR.mkdir(parents=True, exist_ok=True)
    log_handle = LOG_FILE.open("a", encoding="utf-8")
    creationflags = 0
    extra: dict[str, object] = {}
    if os.name == "nt":
        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "DETACHED_PROCESS", 0)
        )
    else:
        extra["start_new_session"] = True

    try:
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "SIM_RUN_ID": str(time.time_ns())}
        process = subprocess.Popen(
            [sys.executable, "-m", "traffic_system.simulator.simulate"],
            cwd=str(PROJECT_ROOT),
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            close_fds=True,
            creationflags=creationflags,
            env=env,
            **extra,
        )
    except Exception as exc:
        log_handle.close()
        return SimulationStatus(False, "Erreur simulateur", detail=str(exc))
    finally:
        try:
            log_handle.close()
        except OSError:
            pass

    _write_pid(process.pid)
    return SimulationStatus(True, "Simulation en cours", pid=process.pid)


def stop_simulation() -> SimulationStatus:
    status = get_simulation_status()
    if not status.running or status.pid is None:
        _clear_pid()
        return SimulationStatus(False, "Simulation arrêtée")

    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(status.pid), "/T", "/F"],
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
            if _pid_running(status.pid):
                subprocess.run(
                    [
                        "powershell",
                        "-NoProfile",
                        "-Command",
                        f"Stop-Process -Id {status.pid} -Force",
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
        else:
            os.kill(status.pid, signal.SIGTERM)
    except Exception as exc:
        return SimulationStatus(True, "Erreur arrêt simulateur", pid=status.pid, detail=str(exc))

    if not _wait_stopped(status.pid):
        return SimulationStatus(
            True,
            "Erreur arrêt simulateur",
            pid=status.pid,
            detail="Le processus est encore actif.",
        )

    _clear_pid()
    return SimulationStatus(False, "Simulation arrêtée")


def restart_simulation() -> SimulationStatus:
    stopped = stop_simulation()
    if stopped.running:
        return stopped
    return start_simulation()


def reset_realtime_tables() -> SimulationStatus:
    try:
        settings = get_settings()
        engine = get_engine(settings.database_url)
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    TRUNCATE TABLE
                        traffic_events,
                        traffic_vehicle_latest,
                        traffic_minute_rollups
                    RESTART IDENTITY
                    """
                )
            )
    except SQLAlchemyError as exc:
        return SimulationStatus(False, "Erreur reset PostgreSQL", detail=str(exc))
    except Exception as exc:
        return SimulationStatus(False, "Erreur reset démonstration", detail=str(exc))
    return SimulationStatus(False, "Données temps réel vidées")


def restart_demo_from_zero() -> SimulationStatus:
    stopped = stop_simulation()
    if stopped.running:
        return stopped
    reset_status = reset_realtime_tables()
    if "Erreur" in reset_status.label:
        return reset_status
    return start_simulation()


def read_recent_log_lines(limit: int = 12) -> str:
    if not LOG_FILE.exists():
        return ""
    try:
        lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(lines[-max(1, int(limit)) :])
