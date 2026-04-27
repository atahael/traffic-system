from __future__ import annotations

import argparse

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from traffic_system.config.settings import get_settings
from traffic_system.database.db import get_engine


def _count_events(engine) -> int:
    with engine.begin() as conn:
        return int(conn.execute(text("SELECT COUNT(*) FROM traffic_events")).scalar() or 0)


def reset_events(*, yes: bool) -> None:
    settings = get_settings()
    engine = get_engine(settings.database_url)

    before = _count_events(engine)
    print(f"Evenements avant reset : {before}")

    if not yes:
        print()
        print("Reset annule.")
        print("Pour vider les tables temps reel, relance avec :")
        print("traffic-reset --yes")
        return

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

    after = _count_events(engine)
    print(f"Evenements apres reset : {after}")
    print("OK : tables temps reel videes. La base et la structure sont conservees.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Vide les tables temps reel avant une nouvelle demo."
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Confirme le reset de traffic_events.",
    )
    args = parser.parse_args()

    try:
        reset_events(yes=args.yes)
    except SQLAlchemyError as exc:
        print("Erreur PostgreSQL pendant le reset.")
        print("Verifiez DATABASE_URL, PostgreSQL et la table traffic_events.")
        print(str(exc))


if __name__ == "__main__":
    main()
