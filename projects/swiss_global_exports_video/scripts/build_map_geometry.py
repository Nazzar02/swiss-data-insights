from __future__ import annotations

import json
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"

WORLD_URL = "https://raw.githubusercontent.com/datasets/geo-countries/master/data/countries.geojson"


def quantize_coord(value: float) -> float:
    return round(float(value), 2)


def simplify_ring(ring: list[list[float]]) -> list[list[float]]:
    if len(ring) <= 12:
        sampled = ring
    else:
        step = max(1, len(ring) // 70)
        sampled = ring[::step]
        if sampled[-1] != ring[-1]:
            sampled.append(ring[-1])
    compact = [[quantize_coord(lon), quantize_coord(lat)] for lon, lat in sampled]
    return compact if len(compact) >= 4 else [[quantize_coord(lon), quantize_coord(lat)] for lon, lat in ring[:4]]


def simplify_polygon(poly: list[list[list[float]]]) -> list[list[list[float]]]:
    if not poly:
        return poly
    outer = simplify_ring(poly[0])
    holes = [simplify_ring(ring) for ring in poly[1:] if len(ring) > 18]
    return [outer, *holes]


def simplify_geometry(geom: dict) -> dict:
    if geom["type"] == "Polygon":
        coords = [simplify_polygon(geom["coordinates"])]
    elif geom["type"] == "MultiPolygon":
        coords = [simplify_polygon(poly) for poly in geom["coordinates"]]
    else:
        coords = geom["coordinates"]
    return {"type": geom["type"], "coordinates": coords if geom["type"] == "MultiPolygon" else coords[0]}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    raw_path = RAW / "natural_earth_countries.geojson"
    out_path = PROCESSED / "world_simplified.geojson"

    if not raw_path.exists():
        urllib.request.urlretrieve(WORLD_URL, raw_path)

    world = json.loads(raw_path.read_text(encoding="utf-8"))
    features = []
    keep_props = ["ISO_A3", "ADM0_A3", "name", "NAME", "ADMIN"]
    for feature in world["features"]:
        props = feature.get("properties", {})
        compact_props = {key: props.get(key) for key in keep_props if props.get(key)}
        geom = simplify_geometry(feature["geometry"])
        features.append(
            {
                "type": "Feature",
                "properties": compact_props,
                "geometry": geom,
            }
        )

    out_path.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
