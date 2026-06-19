from __future__ import annotations

import argparse
import importlib.util
from collections.abc import Sequence

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from traffic_system.config.settings import get_settings
from traffic_system.database.db import get_engine


_REQUIRED_IMPORTS = {
    "altair": "altair",
    "numpy": "numpy",
    "pandas": "pandas",
    "psycopg2": "psycopg2",
    "pydeck": "pydeck",
    "python-dotenv": "dotenv",
    "SQLAlchemy": "sqlalchemy",
    "streamlit": "streamlit",
    "streamlit-autorefresh": "streamlit_autorefresh",
}


def _safe_database_url(database_url: str) -> str:
    try:
        return make_url(database_url).render_as_string(hide_password=True)
    except Exception:
        return "<DATABASE_URL invalide>"


def _check_imports() -> list[str]:
    missing: list[str] = []
    for package_name, import_name in _REQUIRED_IMPORTS.items():
        if importlib.util.find_spec(import_name) is None:
            missing.append(package_name)
    return missing


def _check_database(database_url: str) -> tuple[bool, str]:
    try:
        engine = get_engine(database_url)
        with engine.begin() as conn:
            conn.execute(text("SELECT 1"))
            rows = conn.execute(
                text(
                    """
                    SELECT name, to_regclass('public.' || name) AS table_name
                    FROM (
                      VALUES
                        ('traffic_events'),
                        ('traffic_vehicle_latest'),
                        ('traffic_minute_rollups')
                    ) AS required(name)
                    """
                )
            ).mappings()
            missing = [row["name"] for row in rows if row["table_name"] is None]
        if missing:
            return (
                False,
                "Connexion OK, mais tables absentes: "
                + ", ".join(missing)
                + ". Lance traffic-bootstrap.",
            )
        return True, "Connexion OK et tables temps reel presentes."
    except SQLAlchemyError as exc:
        return False, str(exc)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verifie l'installation locale du projet traffic-system."
    )
    parser.add_argument(
        "--check-db",
        action="store_true",
        help="Teste aussi la connexion PostgreSQL et la presence de traffic_events.",
    )
    args = parser.parse_args(argv)

    settings = get_settings()

    print("Traffic System Doctor")
    print("-" * 62)
    print(f"Ville                 : {settings.city}")
    print(f"DATABASE_URL          : {_safe_database_url(settings.database_url)}")
    print(f"Vehicules simules max : {settings.simulator_vehicle_count}")
    print(f"Vehicules au depart   : {settings.simulator_initial_vehicles}")
    print(f"Croissance vehicules  : {settings.simulator_vehicle_growth_per_second}/s")
    print(f"Debit simulateur min. : {settings.simulator_events_per_second}/s")
    print(f"Fuseau simulateur     : {settings.simulator_timezone}")
    print(f"Fenetre KPI dashboard : {settings.live_window_minutes} min")
    print()

    missing = _check_imports()
    if missing:
        print("Dependances manquantes :")
        for package_name in missing:
            print(f"- {package_name}")
        print()
        print("Installe avec : pip install -r requirements.txt")
        return 1

    print("Dependances Python    : OK")

    if args.check_db:
        ok, message = _check_database(settings.database_url)
        print(f"PostgreSQL            : {'OK' if ok else 'ERREUR'}")
        print(message)
        return 0 if ok else 1

    print("PostgreSQL            : non teste (ajoute --check-db)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
