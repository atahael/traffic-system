from __future__ import annotations

import pandas as pd

from traffic_system.processing.advisor import (
    answer_traffic_question,
    build_traffic_advice,
)
from traffic_system.processing.metrics import LiveMetrics, congestion_index, congestion_label
from traffic_system.processing.routes import (
    corridor_trip_fit,
    rank_routes_for_trip,
    route_candidates_for_trip,
    route_fit_score,
)
from traffic_system.simulator.rabat_corridors import rabat_corridors


def test_congestion_index_is_bounded() -> None:
    assert congestion_index(45, 45) == 0.0
    assert congestion_index(20, 40) == 0.5
    assert congestion_index(0, 40) == 1.0
    assert congestion_index(80, 40) == 0.0
    assert congestion_index(40, 0) == 0.0


def test_congestion_label_thresholds() -> None:
    assert congestion_label(0.24) == "FAIBLE"
    assert congestion_label(0.25) == "MOYEN"
    assert congestion_label(0.50) == "ELEVE"


def test_advisor_accepts_accented_questions() -> None:
    summary = pd.DataFrame(
        [
            {
                "corridor_id": "RABAT_TEST",
                "nom": "Corridor test",
                "avg_speed_kmh": 18.0,
                "active_vehicles": 42,
                "events_per_min": 12.0,
                "congestion_index": 0.58,
            }
        ]
    )
    rollup = pd.DataFrame(
        {
            "avg_speed_kmh": [31, 29, 27, 20, 19, 18],
            "congestion_index": [0.20, 0.23, 0.25, 0.44, 0.48, 0.58],
        }
    )
    live = LiveMetrics(
        avg_speed_kmh=20.0,
        active_vehicles=42,
        events_per_min=12.0,
        congestion_index=0.55,
        congestion_level="ELEVE",
    )
    advice = build_traffic_advice(
        live=live,
        summary=summary,
        rollup=rollup,
        total_vehicles=400,
    )

    answer = answer_traffic_question(
        question="Quelle décision prendre pour les véhicules ?",
        advice=advice,
        live=live,
        summary=summary,
        total_vehicles=400,
    )

    assert "Decision" in answer or "Décision" in answer
    assert "Corridor test" in answer


def test_route_ranking_combines_trip_fit_and_live_traffic() -> None:
    summary = pd.DataFrame(
        [
            {
                "corridor_id": "RABAT_AGDAL_HASSAN",
                "nom": "Agdal vers Hassan",
                "avg_speed_kmh": 42.0,
                "events_per_min": 4.0,
                "congestion_index": 0.12,
            },
            {
                "corridor_id": "RABAT_OCEAN_MEDINA",
                "nom": "Ocean vers centre",
                "avg_speed_kmh": 20.0,
                "events_per_min": 18.0,
                "congestion_index": 0.55,
            },
        ]
    )

    routes = rank_routes_for_trip(summary, origin="Agdal", destination="Hassan")

    assert routes
    assert routes[0].corridor_id == "RABAT_AGDAL_HASSAN"
    assert routes[0].trip_label == "Agdal -> Hassan via Agdal vers Hassan"


def test_route_fit_score_accepts_accents() -> None:
    assert route_fit_score("Centre-ville vers Medina", "Centre-ville", "Medina") > 1.0


def test_corridor_trip_fit_prioritizes_requested_trip() -> None:
    requested = corridor_trip_fit(
        "RABAT_AGDAL_HASSAN",
        "Agdal vers Hassan",
        "Agdal",
        "Hassan",
    )
    unrelated = corridor_trip_fit(
        "RABAT_HAY_RIAD_SOUISSI",
        "Hay Riad vers Souissi",
        "Agdal",
        "Hassan",
    )

    assert requested > unrelated
    assert requested == 1.0


def test_route_candidates_fall_back_to_corridor_catalog_without_live_data() -> None:
    routes = route_candidates_for_trip(
        pd.DataFrame(),
        corridors=rabat_corridors(),
        origin="Agdal",
        destination="Hassan",
    )

    assert routes
    assert routes[0].label == "Itineraire optimal"
    assert routes[0].has_live_data is False
    assert routes[0].corridor_id == "RABAT_AGDAL_HASSAN"
