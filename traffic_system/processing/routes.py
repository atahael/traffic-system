from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Protocol, Sequence
import unicodedata

import pandas as pd


RABAT_ROUTE_POINTS: dict[str, list[str]] = {
    "Agdal": ["agdal"],
    "Hassan": ["hassan"],
    "Hay Riad": ["hay riad"],
    "Souissi": ["souissi"],
    "Ocean": ["ocean", "corniche", "plage"],
    "Medina": ["medina", "tour hassan", "centre"],
    "Yacoub El Mansour": ["yacoub", "mansour"],
    "Centre-ville": ["centre", "ville", "allal ben abdellah"],
}

RABAT_CORRIDOR_TRIPS: dict[str, tuple[str, str]] = {
    "RABAT_AGDAL_HASSAN": ("Agdal", "Hassan"),
    "RABAT_HAY_RIAD_SOUISSI": ("Hay Riad", "Souissi"),
    "RABAT_OCEAN_MEDINA": ("Ocean", "Medina"),
    "RABAT_YACOUB_EL_MANSOUR_CENTER": ("Yacoub El Mansour", "Centre-ville"),
}


@dataclass(frozen=True)
class RouteRecommendation:
    corridor_id: str
    corridor_name: str
    label: str
    origin: str
    destination: str
    score: float
    congestion_index: float
    avg_speed_kmh: float
    events_per_min: float
    has_live_data: bool = True

    @property
    def trip_label(self) -> str:
        return f"{self.origin} -> {self.destination} via {self.corridor_name}"


class CorridorLike(Protocol):
    corridor_id: str
    name: str


def route_points() -> list[str]:
    return list(RABAT_ROUTE_POINTS.keys())


def corridor_trip_points(corridor_id: str) -> tuple[str, str] | None:
    return RABAT_CORRIDOR_TRIPS.get(corridor_id)


def _normalize_text(value: str) -> str:
    without_accents = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in without_accents if not unicodedata.combining(ch)).lower()


def _safe_float(value: object, default: float = 0.0) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(parsed):
        return default
    return parsed


def _safe_max(series: pd.Series) -> float:
    if series.empty:
        return 1.0
    maximum = _safe_float(series.max(), 1.0)
    return maximum if maximum > 0 else 1.0


def route_fit_score(route_name: str, origin: str, destination: str) -> float:
    text = _normalize_text(route_name)
    origin_tokens = [_normalize_text(token) for token in RABAT_ROUTE_POINTS.get(origin, [])]
    destination_tokens = [
        _normalize_text(token) for token in RABAT_ROUTE_POINTS.get(destination, [])
    ]
    origin_score = 1.0 if any(token in text for token in origin_tokens) else 0.35
    destination_score = 1.0 if any(token in text for token in destination_tokens) else 0.35
    return origin_score + destination_score


def corridor_trip_fit(corridor_id: str, route_name: str, origin: str, destination: str) -> float:
    """Return how well a corridor matches the requested trip, from 0 to 1.

    The route catalog is the strongest signal. Text matching remains as a
    fallback for future corridors that are not yet mapped in RABAT_CORRIDOR_TRIPS.
    """
    direct = RABAT_CORRIDOR_TRIPS.get(corridor_id)
    requested = (origin, destination)
    reversed_requested = (destination, origin)
    if direct == requested:
        return 1.0
    if direct == reversed_requested:
        return 0.92
    if direct is not None and (origin in direct or destination in direct):
        return 0.55
    normalized = route_fit_score(route_name, origin, destination)
    return min(1.0, max(0.05, (normalized - 0.7) / 1.3))


def rank_routes_for_trip(
    summary: pd.DataFrame,
    *,
    origin: str,
    destination: str,
    limit: int = 3,
) -> list[RouteRecommendation]:
    required = {
        "corridor_id",
        "nom",
        "avg_speed_kmh",
        "events_per_min",
        "congestion_index",
    }
    if summary.empty or origin == destination or not required.issubset(summary.columns):
        return []

    ranked = summary.copy()
    ranked["avg_speed_kmh"] = pd.to_numeric(
        ranked["avg_speed_kmh"], errors="coerce"
    ).fillna(0.0)
    ranked["events_per_min"] = pd.to_numeric(
        ranked["events_per_min"], errors="coerce"
    ).fillna(0.0)
    ranked["congestion_index"] = pd.to_numeric(
        ranked["congestion_index"], errors="coerce"
    ).fillna(1.0).clip(0.0, 1.0)

    max_speed = _safe_max(ranked["avg_speed_kmh"])
    max_flow = _safe_max(ranked["events_per_min"])
    ranked["traffic_score"] = (
        (1.0 - ranked["congestion_index"]) * 0.55
        + (ranked["avg_speed_kmh"] / max_speed) * 0.30
        + (1.0 - ranked["events_per_min"] / max_flow) * 0.15
    )
    ranked["fit_score"] = ranked.apply(
        lambda row: corridor_trip_fit(
            str(row["corridor_id"]), str(row["nom"]), origin, destination
        ),
        axis=1,
    )
    ranked["score"] = ranked["fit_score"] * 0.68 + ranked["traffic_score"] * 0.32
    ranked = ranked.sort_values("score", ascending=False).head(max(1, int(limit)))

    labels = ["Itineraire optimal", "Alternative 1", "Alternative 2"]
    recommendations: list[RouteRecommendation] = []
    for index, (_, row) in enumerate(ranked.reset_index(drop=True).iterrows()):
        recommendations.append(
            RouteRecommendation(
                corridor_id=str(row["corridor_id"]),
                corridor_name=str(row["nom"]),
                label=labels[index] if index < len(labels) else f"Alternative {index}",
                origin=origin,
                destination=destination,
                score=_safe_float(row["score"]),
                congestion_index=_safe_float(row["congestion_index"]),
                avg_speed_kmh=_safe_float(row["avg_speed_kmh"]),
                events_per_min=_safe_float(row["events_per_min"]),
            )
        )
    return recommendations


def route_candidates_for_trip(
    summary: pd.DataFrame,
    *,
    corridors: Sequence[CorridorLike],
    origin: str,
    destination: str,
) -> list[RouteRecommendation]:
    """Return the optimal route first, then alternatives.

    Live traffic data is preferred. If the dashboard has no recent data yet, the
    function still returns inspectable corridor options based on geographic fit.
    """
    if not origin or not destination or origin == destination:
        return []

    live_routes = rank_routes_for_trip(
        summary,
        origin=origin,
        destination=destination,
        limit=len(corridors) or 3,
    )
    routes_by_id = {route.corridor_id: route for route in live_routes}

    if not routes_by_id:
        for corridor in corridors:
            fit_score = corridor_trip_fit(
                corridor.corridor_id, corridor.name, origin, destination
            )
            routes_by_id[corridor.corridor_id] = RouteRecommendation(
                corridor_id=corridor.corridor_id,
                corridor_name=corridor.name,
                label="Corridor sans donnees",
                origin=origin,
                destination=destination,
                score=fit_score,
                congestion_index=0.0,
                avg_speed_kmh=0.0,
                events_per_min=0.0,
                has_live_data=False,
            )

    ranked = sorted(routes_by_id.values(), key=lambda route: route.score, reverse=True)
    labels = ["Itineraire optimal", "Alternative 1", "Alternative 2"]
    relabeled: list[RouteRecommendation] = []
    for index, route in enumerate(ranked[: max(3, min(len(ranked), len(corridors)))]):
        label = labels[index] if index < len(labels) else "Corridor inspectable"
        relabeled.append(
            RouteRecommendation(
                corridor_id=route.corridor_id,
                corridor_name=route.corridor_name,
                label=label,
                origin=route.origin,
                destination=route.destination,
                score=route.score,
                congestion_index=route.congestion_index,
                avg_speed_kmh=route.avg_speed_kmh,
                events_per_min=route.events_per_min,
                has_live_data=route.has_live_data,
            )
        )
    return relabeled
