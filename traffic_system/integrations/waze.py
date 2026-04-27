from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class WazePlace:
    name: str
    address: str
    lat: float | None
    lon: float | None


@dataclass(frozen=True)
class BoundingBox:
    south: float
    west: float
    north: float
    east: float

    def to_query_value(self) -> str:
        return f"{self.south},{self.west};{self.north},{self.east}"


def _clean_host(host: str) -> str:
    host = host.strip().removeprefix("https://").removeprefix("http://").strip("/")
    if (
        not host
        or ".." in host
        or host.startswith(".")
        or host.endswith(".")
        or not re.fullmatch(r"[A-Za-z0-9.-]+", host)
    ):
        raise ValueError("WAZE_API_HOST invalide.")
    return host


def _extract_coordinates(node: dict[str, Any]) -> tuple[float | None, float | None]:
    lat_keys = ("lat", "latitude", "y")
    lon_keys = ("lon", "lng", "longitude", "x")

    lat = next((node.get(k) for k in lat_keys if node.get(k) is not None), None)
    lon = next((node.get(k) for k in lon_keys if node.get(k) is not None), None)

    try:
        return (None if lat is None else float(lat), None if lon is None else float(lon))
    except (TypeError, ValueError):
        return None, None


def _walk_places(payload: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    visited = 0

    def walk(value: Any, depth: int = 0) -> None:
        nonlocal visited
        if depth > 20 or visited > 5000:
            return
        visited += 1
        if isinstance(value, dict):
            lat, lon = _extract_coordinates(value)
            title = value.get("name") or value.get("title") or value.get("description")
            if title is not None and (lat is not None or lon is not None):
                found.append(value)
            for nested in value.values():
                walk(nested, depth + 1)
        elif isinstance(value, list):
            for item in value:
                walk(item, depth + 1)

    walk(payload)
    return found


def autocomplete_places(
    *,
    query: str,
    api_key: str,
    host: str,
    bounding_box: BoundingBox,
    limit: int = 5,
    timeout_seconds: int = 8,
) -> list[WazePlace]:
    query = query.strip()
    if not query:
        return []
    host = _clean_host(host)
    limit = max(1, min(10, int(limit)))
    timeout_seconds = max(1, min(20, int(timeout_seconds)))

    url = (
        f"https://{host}/autocomplete"
        f"?q={quote(query, safe='')}&boundingBox={quote(bounding_box.to_query_value(), safe='')}"
    )
    request = Request(
        url,
        headers={
            "Content-Type": "application/json",
            "x-rapidapi-host": host,
            "x-rapidapi-key": api_key,
        },
        method="GET",
    )

    with urlopen(request, timeout=timeout_seconds) as response:
        payload = json.loads(response.read().decode("utf-8"))

    places: list[WazePlace] = []
    seen: set[tuple[str, float | None, float | None]] = set()
    for raw in _walk_places(payload):
        lat, lon = _extract_coordinates(raw)
        name = str(raw.get("name") or raw.get("title") or raw.get("description") or "Lieu Waze")
        address = str(
            raw.get("address")
            or raw.get("subtitle")
            or raw.get("description")
            or raw.get("city")
            or ""
        )
        key = (name, lat, lon)
        if key in seen:
            continue
        seen.add(key)
        places.append(WazePlace(name=name, address=address, lat=lat, lon=lon))
        if len(places) >= limit:
            break
    return places
