from __future__ import annotations

import argparse
import csv
import json
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
EXTRACT_DIR = RAW_DIR / "_extracted_swissboundaries3d_2026"

SOURCE_POINTS = {
    "France": {"lon": 5.35, "lat": 46.18},
    "Italy": {"lon": 8.75, "lat": 45.32},
    "Germany": {"lon": 8.45, "lat": 47.92},
    "Austria": {"lon": 10.05, "lat": 47.22},
    "Liechtenstein": {"lon": 9.62, "lat": 47.16},
}


def find_map_source() -> Path:
    candidates = [
        RAW_DIR / "08_swissboundaries3d_2026-01_2056_5728.gdb.zip",
        RAW_DIR / "swissboundaries3d_2026.zip",
        *sorted(RAW_DIR.glob("*.gdb.zip")),
        *sorted(RAW_DIR.glob("*swiss*boundaries*.zip")),
        *sorted(RAW_DIR.glob("*.gdb")),
        *sorted(PROJECT_ROOT.glob("*.gdb.zip")),
        *sorted(PROJECT_ROOT.glob("*swiss*boundaries*.zip")),
        *sorted(PROJECT_ROOT.glob("*.gdb")),
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("No swissBOUNDARIES3D zip or GDB file found.")


def extract_if_needed(path: Path) -> Path:
    if path.suffix.lower() != ".zip":
        return path
    gdbs = list(EXTRACT_DIR.glob("*.gdb"))
    if gdbs:
        return gdbs[0]
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as archive:
        archive.extractall(EXTRACT_DIR)
    gdbs = list(EXTRACT_DIR.glob("*.gdb"))
    if not gdbs:
        raise FileNotFoundError(f"No .gdb directory found inside {path}")
    return gdbs[0]


def import_geo_stack():
    try:
        import geopandas as gpd
        import pyogrio
        from shapely.geometry import mapping
        return gpd, pyogrio, mapping
    except ImportError as exc:
        raise SystemExit(
            "Missing geospatial dependencies. Install them with:\n"
            "  python -m pip install geopandas pyogrio shapely pyproj\n"
            "Then rerun src/prepare_map.py."
        ) from exc


def choose_layer(pyogrio, gdb_path: Path) -> str:
    layers = pyogrio.list_layers(gdb_path)
    layer_names = [row[0] for row in layers]
    preferred = [
        name
        for name in layer_names
        if "KANTONSGEBIET" in name.upper() or ("KANTON" in name.upper() and "GEBIET" in name.upper())
    ]
    if not preferred:
        preferred = [name for name in layer_names if "KANTON" in name.upper()]
    if not preferred:
        raise RuntimeError(f"No canton layer found. Available layers: {layer_names}")
    return preferred[0]


def normalize_columns(gdf):
    columns = {col.upper(): col for col in gdf.columns}
    name_col = next((columns[key] for key in ["NAME", "NAME_LANG", "NAME_DE", "KTNAME"] if key in columns), None)
    abbr_col = next((columns[key] for key in ["KANTONSNUM", "KANTON", "KUERZEL", "ABK", "KT"] if key in columns), None)
    if name_col is None:
        for col in gdf.columns:
            if col != gdf.geometry.name and gdf[col].dtype == object:
                name_col = col
                break
    if name_col is None:
        raise RuntimeError(f"Could not identify canton name column. Columns: {list(gdf.columns)}")
    gdf = gdf.copy()
    gdf["canton_name"] = gdf[name_col].astype(str)
    gdf["canton_abbr"] = gdf[abbr_col].astype(str) if abbr_col else ""
    code_map = {
        "Zürich": "ZH", "Bern": "BE", "Luzern": "LU", "Uri": "UR", "Schwyz": "SZ",
        "Obwalden": "OW", "Nidwalden": "NW", "Glarus": "GL", "Zug": "ZG",
        "Fribourg": "FR", "Solothurn": "SO", "Basel-Stadt": "BS",
        "Basel-Landschaft": "BL", "Schaffhausen": "SH", "Appenzell Ausserrhoden": "AR",
        "Appenzell Innerrhoden": "AI", "St. Gallen": "SG", "Graubünden": "GR",
        "Aargau": "AG", "Thurgau": "TG", "Ticino": "TI", "Vaud": "VD",
        "Valais": "VS", "Neuchâtel": "NE", "Genève": "GE", "Jura": "JU",
    }
    gdf["canton_abbr"] = gdf.apply(
        lambda row: code_map.get(str(row["canton_name"]).split(" / ")[0], row["canton_abbr"]),
        axis=1,
    )
    return gdf[["canton_name", "canton_abbr", gdf.geometry.name]]


def export_geojsons(gdf, high_path: Path, simplified_path: Path) -> None:
    high_path.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(high_path, driver="GeoJSON")
    simplified = gdf.copy()
    projected = simplified.to_crs(2056)
    projected["geometry"] = projected.geometry.make_valid().simplify(120, preserve_topology=True)
    simplified = projected.to_crs(4326)
    simplified.to_file(simplified_path, driver="GeoJSON")


def read_flows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_flow_points(gdf, mapping, flow_csv: Path, out_path: Path) -> None:
    flows = read_flows(flow_csv)
    if not flows:
        print(f"Skipping flow_points.json because {flow_csv} does not exist yet.")
        return
    centroids = {}
    metric = gdf.to_crs(2056)
    for _, row in metric.iterrows():
        point = row.geometry.representative_point()
        lonlat = gdf.loc[gdf["canton_abbr"] == row["canton_abbr"]].geometry.iloc[0].representative_point()
        centroids[row["canton_abbr"]] = {
            "x_2056": float(point.x),
            "y_2056": float(point.y),
            "lon": float(lonlat.x),
            "lat": float(lonlat.y),
            "canton": row["canton_name"],
        }
    def workers_value(row: dict) -> float:
        return float(row.get("cross_border_workers") or row.get("workers") or 0)

    max_workers = max(workers_value(row) for row in flows if workers_value(row) > 0)
    features = []
    for row in flows:
        target = centroids.get(row["canton_abbr"])
        source_country = row.get("residence_country") or row.get("country")
        canton_name = row.get("canton_name") or row.get("canton")
        source = SOURCE_POINTS.get(source_country)
        if not target or not source:
            continue
        workers = workers_value(row)
        features.append(
            {
                "residence_country": source_country,
                "country": source_country,
                "canton_name": canton_name,
                "canton": canton_name,
                "canton_abbr": row["canton_abbr"],
                "cross_border_workers": workers,
                "workers": workers,
                "source": source,
                "target": {"lon": target["lon"], "lat": target["lat"]},
                "weight": workers / max_workers,
            }
        )
    features.sort(key=lambda item: item["workers"], reverse=True)
    out_path.write_text(
        json.dumps({"flows": features, "sources": SOURCE_POINTS}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote flow points: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare swisstopo canton GeoJSON for video.")
    parser.add_argument("--source", type=Path, default=None)
    args = parser.parse_args()
    gpd, pyogrio, mapping = import_geo_stack()
    source = args.source or find_map_source()
    gdb_path = extract_if_needed(source)
    layer = choose_layer(pyogrio, gdb_path)
    print(f"Reading layer: {layer}")
    gdf = gpd.read_file(gdb_path, layer=layer)
    gdf = normalize_columns(gdf)
    if gdf.crs is None:
        gdf = gdf.set_crs(2056)
    gdf = gdf.to_crs(4326)
    gdf["geometry"] = gdf.geometry.make_valid()
    gdf = gdf[~gdf.geometry.is_empty].copy()
    gdf = gdf.sort_values("canton_abbr")
    high = PROCESSED_DIR / "cantons_2026.geojson"
    simplified = PROCESSED_DIR / "cantons_2026_simplified.geojson"
    export_geojsons(gdf, high, simplified)
    print(f"Wrote high quality GeoJSON: {high}")
    print(f"Wrote simplified GeoJSON: {simplified}")
    write_flow_points(gdf, mapping, PROCESSED_DIR / "canton_flows_latest.csv", PROCESSED_DIR / "flow_points.json")


if __name__ == "__main__":
    main()
