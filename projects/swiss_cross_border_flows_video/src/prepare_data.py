from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

COMMUTER_RAW_NAME = "px-x-0302010000_105_20260429-114936-small.json"
MAP_RAW_NAME = "08_swissboundaries3d_2026-01_2056_5728.gdb.zip"
STATENT_RAW_NAME = "px-x-0602010000_101.px"

COUNTRY_CODES = {
    "207": "Germany",
    "212": "France",
    "218": "Italy",
    "222": "Liechtenstein",
    "229": "Austria",
}

CANTON_ABBR = {
    "Zürich": "ZH",
    "Bern / Berne": "BE",
    "Luzern": "LU",
    "Uri": "UR",
    "Schwyz": "SZ",
    "Obwalden": "OW",
    "Nidwalden": "NW",
    "Glarus": "GL",
    "Zug": "ZG",
    "Fribourg / Freiburg": "FR",
    "Solothurn": "SO",
    "Basel-Stadt": "BS",
    "Basel-Landschaft": "BL",
    "Schaffhausen": "SH",
    "Appenzell Ausserrhoden": "AR",
    "Appenzell Innerrhoden": "AI",
    "St. Gallen": "SG",
    "Graubünden / Grigioni / Grischun": "GR",
    "Aargau": "AG",
    "Thurgau": "TG",
    "Ticino": "TI",
    "Vaud": "VD",
    "Valais / Wallis": "VS",
    "Neuchâtel": "NE",
    "Genève": "GE",
    "Jura": "JU",
}

STATENT_TO_COMMUTER_NAME = {
    "Schweiz": "Suisse",
    **{name: name for name in CANTON_ABBR},
}


@dataclass(frozen=True)
class JsonStatCube:
    ids: list[str]
    sizes: list[int]
    labels: dict[str, dict[str, str]]
    values: list[float | int | None]

    def value_at(self, selectors: dict[str, str]) -> float:
        offset = 0
        stride = 1
        indexes: list[int] = []
        for dim_id in self.ids:
            index = int(self._raw_dimensions[dim_id]["category"]["index"][selectors[dim_id]])  # type: ignore[attr-defined]
            indexes.append(index)
        for index, size in zip(reversed(indexes), reversed(self.sizes)):
            offset += index * stride
            stride *= size
        value = self.values[offset]
        return float(value or 0)


@dataclass(frozen=True)
class PxCube:
    dims: list[str]
    values: dict[str, list[str]]
    codes: dict[str, list[str]]
    data: list[float | None]

    def value_at(self, selectors: dict[str, str]) -> float | None:
        indexes = []
        for dim in self.dims:
            code_or_value = selectors[dim]
            if code_or_value in self.codes[dim]:
                indexes.append(self.codes[dim].index(code_or_value))
            else:
                indexes.append(self.values[dim].index(code_or_value))
        offset = 0
        stride = 1
        for index, size in zip(reversed(indexes), reversed([len(self.values[dim]) for dim in self.dims])):
            offset += index * stride
            stride *= size
        return self.data[offset]


def copy_raw_aliases() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    aliases = {
        RAW_DIR / "ofs_cross_border_workers.json": RAW_DIR / COMMUTER_RAW_NAME,
        RAW_DIR / "swissboundaries3d_2026.zip": RAW_DIR / MAP_RAW_NAME,
    }
    for source, destination in aliases.items():
        if source.exists() and not destination.exists():
            shutil.copy2(source, destination)
            print(f"Copied raw alias {source.name} -> {destination.name}")


def find_commuter_json() -> Path:
    candidates = [
        RAW_DIR / COMMUTER_RAW_NAME,
        RAW_DIR / "ofs_cross_border_workers.json",
        PROJECT_ROOT / COMMUTER_RAW_NAME,
        *sorted(RAW_DIR.glob("*.json")),
        *sorted(PROJECT_ROOT.glob("*.json")),
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("No OFS cross-border commuters JSON found.")


def find_statent_px() -> Path:
    candidates = [RAW_DIR / STATENT_RAW_NAME, PROJECT_ROOT / STATENT_RAW_NAME, *sorted(RAW_DIR.glob("*.px")), *sorted(PROJECT_ROOT.glob("*.px"))]
    for path in candidates:
        if path.exists() and path.name != "px-x-0602010000_103.px":
            return path
    raise FileNotFoundError("No STATENT 101 PX file found.")


def load_commuter_cube(path: Path) -> JsonStatCube:
    with path.open("r", encoding="utf-8-sig") as handle:
        payload = json.load(handle)
    dataset = payload.get("dataset", payload)
    dimensions = dataset["dimension"]
    ids = dimensions.get("id", dataset.get("id"))
    sizes = dimensions.get("size", dataset.get("size"))
    labels = {dim_id: dimensions[dim_id]["category"]["label"] for dim_id in ids}
    cube = JsonStatCube(ids=ids, sizes=sizes, labels=labels, values=dataset["value"])
    object.__setattr__(cube, "_raw_dimensions", dimensions)
    return cube


def latest_quarter(cube: JsonStatCube) -> str:
    return max(cube.labels["Quartal"], key=lambda q: (int(q[:4]), int(q[-1])))


def parse_px_list(raw: str) -> list[str]:
    return [item.replace('""', '"') for item in re.findall(r'"((?:[^"]|"")*)"', raw, flags=re.S)]


def px_assignment(text: str, keyword: str, dim: str) -> list[str]:
    pattern = rf'{keyword}\("{re.escape(dim)}"\)\s*=\s*(.*?);'
    match = re.search(pattern, text, flags=re.S)
    if not match:
        raise ValueError(f"Could not find {keyword}({dim}) in PX file")
    return parse_px_list(match.group(1))


def load_px_cube(path: Path) -> PxCube:
    text = path.read_text(encoding="iso-8859-15")
    stub = parse_px_list(re.search(r"STUB\s*=\s*(.*?);", text, flags=re.S).group(1))  # type: ignore[union-attr]
    heading = parse_px_list(re.search(r"HEADING\s*=\s*(.*?);", text, flags=re.S).group(1))  # type: ignore[union-attr]
    dims = stub + heading
    values = {dim: px_assignment(text, "VALUES", dim) for dim in dims}
    codes = {dim: px_assignment(text, "CODES", dim) for dim in dims}
    data_match = re.search(r"DATA\s*=\s*(.*?);", text, flags=re.S)
    if not data_match:
        raise ValueError("Could not find DATA block in PX file")
    data = []
    for token in re.findall(r'"[^"]*"|[^\s]+', data_match.group(1)):
        token = token.strip().strip('"')
        if token in {"...", "......", "X", "*", "( )", ""} or set(token) == {"."}:
            data.append(None)
        else:
            data.append(float(token))
    expected = 1
    for dim in dims:
        expected *= len(values[dim])
    if expected != len(data):
        raise ValueError(f"PX data length mismatch: expected {expected}, got {len(data)}")
    return PxCube(dims=dims, values=values, codes=codes, data=data)


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def build_commuter_outputs(cube: JsonStatCube) -> dict[str, Path]:
    quarter = latest_quarter(cube)
    econ_total = "A-U 01-99"
    sex_total = "0"
    canton_rows: list[dict] = []
    country_rows: list[dict] = []
    flow_rows: list[dict] = []

    for canton_code, canton_name in cube.labels["Arbeitskanton"].items():
        workers = cube.value_at(
            {
                "Arbeitskanton": canton_code,
                "Wohnsitzstaat": "000",
                "Wirtschaftsabteilung": econ_total,
                "Geschlecht": sex_total,
                "Quartal": quarter,
            }
        )
        if canton_name != "Suisse":
            canton_rows.append(
                {
                    "quarter": quarter,
                    "canton_code": canton_code,
                    "canton_name": canton_name,
                    "canton_abbr": CANTON_ABBR[canton_name],
                    "cross_border_workers": round(workers, 1),
                }
            )
        for country_code, country in COUNTRY_CODES.items():
            value = cube.value_at(
                {
                    "Arbeitskanton": canton_code,
                    "Wohnsitzstaat": country_code,
                    "Wirtschaftsabteilung": econ_total,
                    "Geschlecht": sex_total,
                    "Quartal": quarter,
                }
            )
            if canton_name != "Suisse" and value > 0:
                row = {
                    "quarter": quarter,
                    "canton_code": canton_code,
                    "canton_name": canton_name,
                    "canton_abbr": CANTON_ABBR[canton_name],
                    "residence_country_code": country_code,
                    "residence_country": country,
                    "cross_border_workers": round(value, 1),
                }
                country_rows.append(row)
                flow_rows.append(row)

    canton_rows.sort(key=lambda row: row["cross_border_workers"], reverse=True)
    country_rows.sort(key=lambda row: row["cross_border_workers"], reverse=True)
    flow_rows.sort(key=lambda row: row["cross_border_workers"], reverse=True)

    paths = {
        "canton_totals": PROCESSED_DIR / "canton_totals_latest.csv",
        "country_to_canton": PROCESSED_DIR / "country_to_canton_flows_latest.csv",
        "canton_flows": PROCESSED_DIR / "canton_flows_latest.csv",
    }
    write_csv(paths["canton_totals"], canton_rows, ["quarter", "canton_code", "canton_name", "canton_abbr", "cross_border_workers"])
    write_csv(
        paths["country_to_canton"],
        country_rows,
        ["quarter", "canton_code", "canton_name", "canton_abbr", "residence_country_code", "residence_country", "cross_border_workers"],
    )
    write_csv(
        paths["canton_flows"],
        flow_rows,
        ["quarter", "canton_code", "canton_name", "canton_abbr", "residence_country_code", "residence_country", "cross_border_workers"],
    )
    print(f"Latest commuter quarter: {quarter}")
    return paths


def build_statent_jobs(px: PxCube) -> Path:
    latest_year = max(int(year) for year in px.values["Jahr"])
    rows: list[dict] = []
    for canton_name_de, canton_code in zip(px.values["Kanton"], px.codes["Kanton"]):
        canton_name = STATENT_TO_COMMUTER_NAME.get(canton_name_de, canton_name_de)
        if canton_name in {"Suisse", "Schweiz"}:
            continue
        value = px.value_at(
            {
                "Jahr": str(latest_year),
                "Kanton": canton_code,
                "Wirtschaftsabteilung": "999",
                "Beobachtungseinheit": "2",
            }
        )
        if value is None:
            continue
        rows.append(
            {
                "year": latest_year,
                "canton_code": canton_code,
                "canton_name": canton_name,
                "canton_abbr": CANTON_ABBR[canton_name],
                "total_jobs": round(value, 0),
            }
        )
    rows.sort(key=lambda row: row["total_jobs"], reverse=True)
    path = PROCESSED_DIR / "cantonal_jobs_latest.csv"
    write_csv(path, rows, ["year", "canton_code", "canton_name", "canton_abbr", "total_jobs"])
    print(f"Latest STATENT jobs year: {latest_year}")
    return path


def build_relative_shares() -> Path:
    commuters = {row["canton_abbr"]: row for row in read_csv(PROCESSED_DIR / "canton_totals_latest.csv")}
    jobs = {row["canton_abbr"]: row for row in read_csv(PROCESSED_DIR / "cantonal_jobs_latest.csv")}
    rows: list[dict] = []
    for abbr, commuter in commuters.items():
        if abbr not in jobs:
            continue
        workers = float(commuter["cross_border_workers"])
        total_jobs = float(jobs[abbr]["total_jobs"])
        share = workers / total_jobs if total_jobs else 0
        rows.append(
            {
                "quarter": commuter["quarter"],
                "jobs_year": jobs[abbr]["year"],
                "canton_name": commuter["canton_name"],
                "canton_abbr": abbr,
                "cross_border_workers": round(workers, 1),
                "total_jobs": round(total_jobs, 0),
                "relative_share": round(share, 6),
                "relative_share_percent": round(share * 100, 2),
            }
        )
    rows.sort(key=lambda row: row["relative_share"], reverse=True)
    path = PROCESSED_DIR / "canton_relative_shares_latest.csv"
    write_csv(
        path,
        rows,
        ["quarter", "jobs_year", "canton_name", "canton_abbr", "cross_border_workers", "total_jobs", "relative_share", "relative_share_percent"],
    )
    return path


def build_geneva_timeseries(commuter_cube: JsonStatCube, px: PxCube) -> Path:
    econ_total = "A-U 01-99"
    sex_total = "0"
    geneva_code_json = next(code for code, label in commuter_cube.labels["Arbeitskanton"].items() if label == "Genève")
    geneva_code_px = px.codes["Kanton"][px.values["Kanton"].index("Genève")]
    quarters_by_year: dict[int, list[str]] = {}
    for quarter in commuter_cube.labels["Quartal"]:
        quarters_by_year.setdefault(int(quarter[:4]), []).append(quarter)

    rows: list[dict] = []
    for year_text in px.values["Jahr"]:
        year = int(year_text)
        if year < 2011 or year not in quarters_by_year:
            continue
        quarter = f"{year}Q4" if f"{year}Q4" in quarters_by_year[year] else max(quarters_by_year[year], key=lambda q: int(q[-1]))
        jobs = px.value_at(
            {
                "Jahr": str(year),
                "Kanton": geneva_code_px,
                "Wirtschaftsabteilung": "999",
                "Beobachtungseinheit": "2",
            }
        )
        if jobs is None:
            continue
        workers = commuter_cube.value_at(
            {
                "Arbeitskanton": geneva_code_json,
                "Wohnsitzstaat": "000",
                "Wirtschaftsabteilung": econ_total,
                "Geschlecht": sex_total,
                "Quartal": quarter,
            }
        )
        share = workers / jobs if jobs else 0
        rows.append(
            {
                "year": year,
                "quarter_used": quarter,
                "canton_name": "Genève",
                "canton_abbr": "GE",
                "cross_border_workers": round(workers, 1),
                "total_jobs": round(jobs, 0),
                "relative_share": round(share, 6),
                "relative_share_percent": round(share * 100, 2),
            }
        )
    path = PROCESSED_DIR / "geneva_relative_share_timeseries.csv"
    write_csv(
        path,
        rows,
        ["year", "quarter_used", "canton_name", "canton_abbr", "cross_border_workers", "total_jobs", "relative_share", "relative_share_percent"],
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare commuter, STATENT jobs, relative-share and Geneva time-series data.")
    parser.add_argument("--commuters", type=Path, default=None)
    parser.add_argument("--statent", type=Path, default=None)
    args = parser.parse_args()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    copy_raw_aliases()
    commuter_cube = load_commuter_cube(args.commuters or find_commuter_json())
    statent_cube = load_px_cube(args.statent or find_statent_px())
    build_commuter_outputs(commuter_cube)
    build_statent_jobs(statent_cube)
    rel = build_relative_shares()
    ge = build_geneva_timeseries(commuter_cube, statent_cube)
    print(f"Wrote relative shares: {rel}")
    print(f"Wrote Geneva time series: {ge}")


if __name__ == "__main__":
    main()
