from __future__ import annotations

import pandas as pd

from traffic_system.dashboard import app


def _sample_summary() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "corridor_id": "RABAT_AGDAL_HASSAN",
                "nom": "Agdal vers Hassan",
                "avg_speed_kmh": 35.0,
                "free_flow_speed_kmh": 45.0,
                "active_vehicles": 12,
                "events_per_min": 42.0,
                "congestion_index": 0.22,
                "congestion_level": "FAIBLE",
            },
            {
                "corridor_id": "RABAT_YACOUB_EL_MANSOUR_CENTER",
                "nom": "Yacoub El Mansour vers centre",
                "avg_speed_kmh": 20.0,
                "free_flow_speed_kmh": 40.0,
                "active_vehicles": 18,
                "events_per_min": 55.0,
                "congestion_index": 0.50,
                "congestion_level": "ELEVE",
            },
        ]
    )


def _sample_rollup() -> pd.DataFrame:
    minutes = pd.date_range("2026-06-15T10:00:00Z", periods=4, freq="min")
    return pd.DataFrame(
        {
            "minute": minutes,
            "avg_speed_kmh": [42.0, 38.0, 35.0, 31.0],
            "active_vehicles": [2, 5, 8, 11],
            "event_count": [12, 25, 41, 59],
            "events_per_min": [12.0, 25.0, 41.0, 59.0],
            "congestion_index": [0.05, 0.14, 0.22, 0.31],
            "congestion_level": ["FAIBLE", "FAIBLE", "FAIBLE", "MOYEN"],
        }
    )


def test_all_dashboard_graphs_render_valid_altair_specs() -> None:
    summary = _sample_summary()
    rollup = _sample_rollup()

    charts = [
        app._graphique_vitesse(rollup),
        app._graphique_congestion(rollup),
        app._graphique_volume(rollup),
        app._graphique_flux_corridors(summary),
        app._graphique_vitesse_corridors(summary),
        app._graphique_risque_corridors(summary),
        app._graphique_matrice_flux_congestion(summary),
        app._graphique_ecart_vitesse(summary),
        app._graphique_distribution_congestion(summary),
        app._graphique_indice_operationnel(rollup),
    ]

    for chart in charts:
        spec = chart.to_dict()
        assert "$schema" in spec
        assert spec.get("height") or spec.get("layer")
