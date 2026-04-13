from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import pandas as pd

from config import CANTON_ABBR_TO_CANONICAL


def ensure_output_dirs(paths: list[Path]) -> None:
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)


def maybe_fix_mojibake(value: object) -> object:
    if not isinstance(value, str):
        return value
    if "Ãƒ" not in value and "Ã‚" not in value and "Ã¢" not in value:
        return value
    try:
        repaired = value.encode("latin1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return value
    return repaired


def normalize_text(value: object) -> object:
    if not isinstance(value, str):
        return value
    value = maybe_fix_mojibake(value)
    value = unicodedata.normalize("NFKC", value)
    value = value.replace("â€™", "'").replace("â€“", "-").replace("â€”", "-")
    return " ".join(value.split())


def text_key(value: str) -> str:
    normalized = normalize_text(value)
    assert isinstance(normalized, str)
    decomposed = unicodedata.normalize("NFKD", normalized)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return ascii_only.lower()


CANONICAL_CANTON_NAMES = list(CANTON_ABBR_TO_CANONICAL.values())

_ALIAS_PAIRS = {
    "Zurich": "Z\u00fcrich",
    "Geneva": "Gen\u00e8ve",
    "Basel Stadt": "Basel-Stadt",
    "Basel City": "Basel-Stadt",
    "Graubuenden / Grigioni / Grischun": "Graub\u00fcnden / Grigioni / Grischun",
    "Graubunden / Grigioni / Grischun": "Graub\u00fcnden / Grigioni / Grischun",
    "Neuchatel": "Neuch\u00e2tel",
}

CANTON_NAME_LOOKUP = {text_key(name): name for name in CANONICAL_CANTON_NAMES}
CANTON_NAME_LOOKUP.update(
    {text_key(alias): canonical for alias, canonical in _ALIAS_PAIRS.items()}
)


def canonicalize_canton_name(value: str) -> str:
    key = text_key(value)
    if key not in CANTON_NAME_LOOKUP:
        raise KeyError(f"Unknown canton name: {value}")
    return CANTON_NAME_LOOKUP[key]


def canton_name_to_abbr(value: str) -> str:
    canonical = canonicalize_canton_name(value)
    for abbr, name in CANTON_ABBR_TO_CANONICAL.items():
        if name == canonical:
            return abbr
    raise KeyError(f"No abbreviation found for canton: {value}")


def standardize_frame_strings(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    object_columns = result.select_dtypes(include=["object", "string"]).columns
    for column in object_columns:
        result[column] = result[column].map(normalize_text)
    return result


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def round_for_export(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    integer_columns = [
        "ai_job_postings",
        "total_jobs",
        "total_establishments",
        "it_jobs",
        "finance_jobs",
        "research_education_jobs",
        "pharma_chemicals_jobs",
        "consulting_jobs",
    ]
    for column in integer_columns:
        if column in result.columns:
            result[column] = result[column].round(0).astype(int)

    two_decimal_columns = [
        "ai_per_10000_total_jobs",
        "it_share",
        "finance_share",
        "research_education_share",
        "pharma_chemicals_share",
        "consulting_share",
    ]
    for column in two_decimal_columns:
        if column in result.columns:
            result[column] = result[column].round(2)
    return result
