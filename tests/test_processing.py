from __future__ import annotations

import pandas as pd

from traffic_system.processing.advisor import (
    answer_traffic_question,
    build_traffic_advice,
)
from traffic_system.processing.metrics import LiveMetrics, congestion_index, congestion_label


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
