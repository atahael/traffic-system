from __future__ import annotations

from dataclasses import dataclass
import math
import unicodedata

import pandas as pd

from traffic_system.processing.metrics import LiveMetrics


@dataclass(frozen=True)
class TrafficAdvice:
    status: str
    priority: str
    observation: str
    decision: str
    reason: str
    risk_level: str
    prediction: str
    confidence: str
    next_actions: list[str]


_TRAFFIC_KEYWORDS = {
    "anticiper",
    "axe",
    "bouchon",
    "carte",
    "chemin",
    "circulation",
    "congestion",
    "corridor",
    "decision",
    "embouteillage",
    "feu",
    "feux",
    "flux",
    "forecast",
    "itineraire",
    "intervention",
    "kpi",
    "map",
    "prediction",
    "prevoir",
    "priorite",
    "rabat",
    "ralentissement",
    "risque",
    "route",
    "trafic",
    "traffic",
    "vehicule",
    "vitesse",
    "voiture",
    "waze",
}


def _is_traffic_question(question: str) -> bool:
    normalized = _normalize_text(question)
    return any(keyword in normalized for keyword in _TRAFFIC_KEYWORDS)


def _normalize_text(value: str) -> str:
    without_accents = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in without_accents if not unicodedata.combining(ch)).lower()


def _numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series([0.0] * len(df), index=df.index, dtype="float64")
    return pd.to_numeric(df[column], errors="coerce").fillna(0.0).astype(float)


def _safe_max(values: pd.Series) -> float:
    if values.empty:
        return 1.0
    maximum = float(values.max())
    if not math.isfinite(maximum) or maximum <= 0:
        return 1.0
    return maximum


def _safe_float(value: object, default: float = 0.0) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(parsed):
        return default
    return parsed


def _trend_from_rollup(rollup: pd.DataFrame) -> tuple[str, float, float]:
    required = {"avg_speed_kmh", "congestion_index"}
    if rollup.empty or len(rollup) < 4 or not required.issubset(rollup.columns):
        return "stable", 0.0, 0.0

    tail = rollup.tail(min(8, len(rollup)))
    half = max(1, len(tail) // 2)
    previous = tail.iloc[:half]
    current = tail.iloc[half:]

    prev_speed = float(_numeric_series(previous, "avg_speed_kmh").mean())
    curr_speed = float(_numeric_series(current, "avg_speed_kmh").mean())
    prev_congestion = float(_numeric_series(previous, "congestion_index").mean())
    curr_congestion = float(_numeric_series(current, "congestion_index").mean())

    speed_delta = curr_speed - prev_speed
    congestion_delta = curr_congestion - prev_congestion

    if speed_delta < -2.0 and congestion_delta > 0.04:
        return "degradation", speed_delta, congestion_delta
    if speed_delta > 2.0 and congestion_delta < -0.04:
        return "amelioration", speed_delta, congestion_delta
    return "stable", speed_delta, congestion_delta


def _priority_corridor(summary: pd.DataFrame) -> dict | None:
    if summary.empty:
        return None

    ranked = summary.copy()
    congestion = _numeric_series(ranked, "congestion_index").clip(0.0, 1.0)
    flow = _numeric_series(ranked, "events_per_min")
    vehicles = _numeric_series(ranked, "active_vehicles")
    ranked["priority_score"] = (
        congestion * 0.65
        + (flow / _safe_max(flow)) * 0.25
        + (vehicles / _safe_max(vehicles)) * 0.10
    )
    return dict(ranked.sort_values("priority_score", ascending=False).iloc[0])


def build_traffic_advice(
    *,
    live: LiveMetrics,
    summary: pd.DataFrame,
    rollup: pd.DataFrame,
    total_vehicles: int,
) -> TrafficAdvice:
    priority = _priority_corridor(summary)
    trend, speed_delta, congestion_delta = _trend_from_rollup(rollup)

    active_ratio = live.active_vehicles / max(1, total_vehicles)
    network_pressure = live.congestion_index

    if priority is None:
        return TrafficAdvice(
            status="Aucune donnee exploitable",
            priority="Aucun corridor prioritaire",
            observation="Le systeme ne dispose pas encore d'assez de donnees recentes.",
            decision="Lancer ou verifier le simulateur avant de prendre une decision.",
            reason="Sans flux recent, les indicateurs ne permettent pas d'evaluer le trafic.",
            risk_level="Indetermine",
            prediction="Impossible d'anticiper l'evolution sans donnees recentes.",
            confidence="Faible",
            next_actions=[
                "Verifier que le simulateur tourne.",
                "Attendre quelques secondes pour alimenter les indicateurs.",
                "Controler la connexion PostgreSQL si les donnees restent vides.",
            ],
        )

    corridor_name = str(priority.get("nom", priority.get("corridor_id", "corridor")))
    corridor_ci = _safe_float(priority.get("congestion_index", 0.0))
    corridor_speed = _safe_float(priority.get("avg_speed_kmh", 0.0))
    corridor_flow = _safe_float(priority.get("events_per_min", 0.0))

    if corridor_ci >= 0.5 or (trend == "degradation" and network_pressure >= 0.35):
        risk = "Eleve"
        status = "Risque de congestion critique"
        decision = (
            "Prioriser ce corridor : renforcer la surveillance, preparer une intervention "
            "et proposer des itineraires alternatifs."
        )
        actions = [
            "Surveiller le corridor prioritaire sur la carte.",
            "Comparer sa vitesse avec la vitesse libre de reference.",
            "Reduire la pression sur l'axe via deviation ou regulation de feux.",
        ]
        prediction = (
            "Si la tendance continue, le corridor risque de rester congestionne dans les prochaines minutes."
        )
        confidence = "Elevee" if trend == "degradation" else "Moyenne"
    elif corridor_ci >= 0.25 or active_ratio >= 0.75:
        risk = "Moyen"
        status = "Trafic sous surveillance"
        decision = (
            "Garder le corridor en observation et anticiper une action si la vitesse continue de baisser."
        )
        actions = [
            "Observer l'evolution sur les 5 prochaines minutes.",
            "Identifier si le ralentissement est localise ou general.",
            "Preparer une recommandation d'itineraire alternatif si l'indice augmente.",
        ]
        prediction = (
            "Le trafic peut basculer vers une congestion plus forte si le flux augmente ou si la vitesse baisse."
        )
        confidence = "Moyenne"
    else:
        risk = "Faible"
        status = "Trafic globalement fluide"
        decision = "Maintenir la supervision normale, aucune action corrective immediate."
        actions = [
            "Continuer le monitoring temps reel.",
            "Verifier les pics de flux par corridor.",
            "Conserver l'historique pour comparaison avec les heures de pointe.",
        ]
        prediction = "A court terme, le trafic devrait rester fluide si le flux reste au meme niveau."
        confidence = "Moyenne" if trend != "degradation" else "Faible"

    if trend == "degradation":
        observation_trend = (
            f"La tendance se degrade : vitesse {speed_delta:.1f} km/h, "
            f"congestion +{congestion_delta:.2f}."
        )
    elif trend == "amelioration":
        observation_trend = (
            f"La situation s'ameliore : vitesse +{speed_delta:.1f} km/h, "
            f"congestion {congestion_delta:.2f}."
        )
    else:
        observation_trend = "La tendance recente est globalement stable."

    observation = (
        f"Le corridor le plus prioritaire est {corridor_name}. "
        f"Il presente une vitesse moyenne de {corridor_speed:.1f} km/h, "
        f"un flux de {corridor_flow:.1f} evenements/min et un indice de congestion "
        f"de {corridor_ci:.2f}. {observation_trend}"
    )

    reason = (
        "La decision combine l'indice de congestion, le flux observe, le nombre de "
        "vehicules actifs et la tendance vitesse/congestion."
    )

    return TrafficAdvice(
        status=status,
        priority=corridor_name,
        observation=observation,
        decision=decision,
        reason=reason,
        risk_level=risk,
        prediction=prediction,
        confidence=confidence,
        next_actions=actions,
    )


def answer_traffic_question(
    *,
    question: str,
    advice: TrafficAdvice,
    live: LiveMetrics,
    summary: pd.DataFrame,
    total_vehicles: int,
) -> str:
    question_clean = question.strip()
    if not question_clean:
        return "Pose-moi une question sur le trafic, la carte, les KPI ou la décision à prendre."

    if not _is_traffic_question(question_clean):
        return (
            "Je ne peux répondre qu'aux questions liées au trafic urbain de ce projet : "
            "congestion, corridors, vitesse, flux, carte, KPI et décisions opérationnelles."
        )

    q = _normalize_text(question_clean)
    active_ratio = live.active_vehicles / max(1, total_vehicles)

    if "que faire" in q or "decision" in q or "best" in q:
        actions = "\n".join(f"- {action}" for action in advice.next_actions)
        return (
            f"Décision recommandée : {advice.decision}\n\n"
            f"Corridor prioritaire : {advice.priority}\n"
            f"Niveau de risque : {advice.risk_level}\n\n"
            f"Actions :\n{actions}"
        )

    if "prediction" in q or "prevoir" in q or "anticip" in q or "forecast" in q:
        return (
            f"Anticipation : {advice.prediction}\n"
            f"Niveau de confiance : {advice.confidence}\n"
            f"Corridor à suivre : {advice.priority}"
        )

    if "pourquoi" in q or "reason" in q:
        return f"{advice.reason}\n\nObservation : {advice.observation}"

    if "prior" in q or "corridor" in q or "axe" in q:
        if summary.empty:
            return "Je ne vois pas encore de corridor prioritaire, car les données récentes sont insuffisantes."
        ranked_summary = summary.copy()
        ranked_summary["_congestion_sort"] = _numeric_series(
            ranked_summary, "congestion_index"
        )
        top = ranked_summary.sort_values("_congestion_sort", ascending=False).iloc[0]
        return (
            f"Le corridor le plus sensible est : {top.get('nom', top.get('corridor_id', 'corridor'))}.\n"
            f"Indice de congestion : {_safe_float(top.get('congestion_index')):.2f}\n"
            f"Vitesse moyenne : {_safe_float(top.get('avg_speed_kmh')):.1f} km/h\n"
            f"Flux : {_safe_float(top.get('events_per_min')):.1f} événements/min"
        )

    if "itineraire" in q or "chemin" in q or "route" in q or "waze" in q:
        if summary.empty:
            return (
                "Je ne peux pas encore recommander de chemin optimal, car les donnees "
                "trafic recentes sont insuffisantes."
            )
        ranked = summary.copy()
        congestion = _numeric_series(ranked, "congestion_index").clip(0.0, 1.0)
        speed = _numeric_series(ranked, "avg_speed_kmh")
        flow = _numeric_series(ranked, "events_per_min")
        ranked["route_score"] = (
            (1.0 - congestion) * 0.55
            + (speed / _safe_max(speed)) * 0.30
            + (1.0 - flow / _safe_max(flow)) * 0.15
        )
        best = ranked.sort_values("route_score", ascending=False).iloc[0]
        return (
            f"Itineraire recommande actuellement : {best.get('nom', best.get('corridor_id', 'corridor'))}.\n"
            f"Pourquoi : congestion {_safe_float(best.get('congestion_index')):.2f}, "
            f"vitesse moyenne {_safe_float(best.get('avg_speed_kmh')):.1f} km/h, "
            f"flux {_safe_float(best.get('events_per_min')):.1f} evenements/min.\n"
            "La suggestion privilegie l'axe le plus fluide dans les donnees en direct."
        )

    if "vehicule" in q or "voiture" in q:
        return (
            f"Le système détecte actuellement {live.active_vehicles} véhicules actifs "
            f"sur {total_vehicles} véhicules simulés, soit {active_ratio * 100:.0f} %. "
            "Cet indicateur permet de savoir si le réseau observé est suffisamment alimenté en données."
        )

    if "vitesse" in q:
        return (
            f"La vitesse moyenne actuelle est de {live.avg_speed_kmh:.1f} km/h. "
            "Une baisse progressive de cette vitesse, surtout avec un flux élevé, indique un risque de congestion."
        )

    if "congestion" in q or "risque" in q or "bouchon" in q or "embouteillage" in q:
        return (
            f"L'indice de congestion actuel est {live.congestion_index:.2f} "
            f"({live.congestion_level}). {advice.observation}"
        )

    if "flux" in q:
        return (
            f"Le flux observé est de {live.events_per_min:.1f} événements/min. "
            "Un flux élevé avec une vitesse qui baisse indique que le corridor doit être surveillé."
        )

    if "carte" in q or "map" in q:
        return (
            "Sur la carte, les corridors sont colorés selon leur état : vert pour fluide, "
            "orange pour surveillance, rouge pour congestion. Les points représentent les véhicules récents."
        )

    if "kpi" in q:
        return (
            "Les KPI principaux sont : état du réseau, véhicules détectés, vitesse moyenne, "
            "indice de congestion et flux observé. Ils résument la situation pour prendre une décision rapidement."
        )

    return (
        f"Voici mon analyse trafic : {advice.observation}\n\n"
        f"Ma recommandation : {advice.decision}"
    )
