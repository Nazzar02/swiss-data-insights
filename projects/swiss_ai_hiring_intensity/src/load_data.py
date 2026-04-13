from __future__ import annotations

from dataclasses import dataclass

import geopandas as gpd
import pandas as pd

from config import (
    GEOJSON_PATH,
    RAW_AI_JOBS_PATH,
    RAW_DIVISION_PATH,
    RAW_SIZE_CLASS_PATH,
    REFERENCE_CANTON_OUTPUT_PATH,
    REFERENCE_HUB_OUTPUT_PATH,
)
from utils import canonicalize_canton_name, canton_name_to_abbr, standardize_frame_strings


@dataclass
class ProjectData:
    ai_jobs: pd.DataFrame
    size_totals: pd.DataFrame
    division_jobs: pd.DataFrame
    canton_shapes: gpd.GeoDataFrame
    reference_canton_output: pd.DataFrame
    reference_hub_output: pd.DataFrame


def read_csv(path: str | bytes | object) -> pd.DataFrame:
    for encoding in ("utf-8", "utf-8-sig", "latin1"):
        try:
            frame = pd.read_csv(path, encoding=encoding)
            return standardize_frame_strings(frame)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", b"", 0, 1, f"Unable to decode {path}")


def load_ai_jobs() -> pd.DataFrame:
    frame = read_csv(RAW_AI_JOBS_PATH)
    frame["canton"] = frame["canton_ofs"].map(canonicalize_canton_name)
    return frame[["canton_abbr", "canton", "ai_job_postings", "source"]].copy()


def load_size_totals() -> pd.DataFrame:
    frame = read_csv(RAW_SIZE_CLASS_PATH)
    frame = frame.loc[
        (frame["canton"] != "Suisse")
        & (frame["size_class"] == "Classe de taille - total")
    ].copy()
    frame["canton"] = frame["canton"].map(canonicalize_canton_name)
    frame["canton_abbr"] = frame["canton"].map(canton_name_to_abbr)
    frame = frame.rename(
        columns={
            "etablissements": "total_establishments",
            "emplois": "total_jobs",
        }
    )
    return frame[["canton_abbr", "canton", "total_establishments", "total_jobs"]]


def load_division_jobs() -> pd.DataFrame:
    frame = read_csv(RAW_DIVISION_PATH)
    frame = frame.loc[frame["canton"] != "Suisse"].copy()
    frame["canton"] = frame["canton"].map(canonicalize_canton_name)
    frame["canton_abbr"] = frame["canton"].map(canton_name_to_abbr)
    frame["division_code"] = (
        frame["division_code"]
        .fillna("")
        .astype(str)
        .str.replace(".0", "", regex=False)
        .str.zfill(2)
    )
    frame = frame.rename(
        columns={
            "etablissements": "establishments",
            "emplois": "jobs",
        }
    )
    return frame[
        [
            "year",
            "canton_abbr",
            "canton",
            "division_code",
            "division_label",
            "establishments",
            "jobs",
        ]
    ]


def load_canton_shapes() -> gpd.GeoDataFrame:
    frame = gpd.read_file(GEOJSON_PATH)
    frame = frame.rename(columns={"canton_name": "canton"})
    frame = standardize_frame_strings(frame)
    frame["canton"] = frame["canton"].map(canonicalize_canton_name)
    return frame[["canton_number", "canton_abbr", "canton", "swisstopo_name", "geometry"]]


def load_project_data() -> ProjectData:
    return ProjectData(
        ai_jobs=load_ai_jobs(),
        size_totals=load_size_totals(),
        division_jobs=load_division_jobs(),
        canton_shapes=load_canton_shapes(),
        reference_canton_output=read_csv(REFERENCE_CANTON_OUTPUT_PATH),
        reference_hub_output=read_csv(REFERENCE_HUB_OUTPUT_PATH),
    )
