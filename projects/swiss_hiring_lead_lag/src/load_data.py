from __future__ import annotations

from datetime import date
from pathlib import Path
import re
from typing import Iterable

import pandas as pd


DEFAULT_DATA_DIR = Path("data")
KOF_PREFERRED_NAMES = ("job_tracker.xlsx",)
WEA_PREFERRED_NAMES = ("wea.xlsx", "wwa.xlsx")
KOF_KEYWORDS = ("job", "tracker", "kof")
WEA_KEYWORDS = ("wea", "wwa", "seco", "activity")


def _normalize_label(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).lower()) if value is not None else ""


def _pick_candidate(
    candidates: Iterable[Path],
    preferred_names: tuple[str, ...],
    keywords: tuple[str, ...],
    label: str,
    excluded: set[Path] | None = None,
) -> Path:
    excluded = excluded or set()
    available = [path for path in sorted(candidates) if path not in excluded]

    if not available:
        raise FileNotFoundError(f"No Excel file left to identify the {label} input.")

    exact_lookup = {path.name.lower(): path for path in available}
    for preferred_name in preferred_names:
        match = exact_lookup.get(preferred_name.lower())
        if match is not None:
            return match

    scored = []
    for path in available:
        token = _normalize_label(path.stem)
        score = sum(1 for keyword in keywords if keyword in token)
        scored.append((score, path))

    scored.sort(key=lambda item: (item[0], item[1].name.lower()), reverse=True)
    if scored and scored[0][0] > 0:
        return scored[0][1]

    if len(available) == 1:
        return available[0]

    names = ", ".join(path.name for path in available)
    raise FileNotFoundError(
        f"Could not identify the {label} file in {DEFAULT_DATA_DIR}. Available files: {names}."
    )


def find_input_files(data_dir: Path = DEFAULT_DATA_DIR) -> dict[str, Path]:
    if not data_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {data_dir}")

    candidates = list(data_dir.glob("*.xlsx"))
    if not candidates:
        raise FileNotFoundError(f"No .xlsx files found in {data_dir}")

    kof_path = _pick_candidate(
        candidates=candidates,
        preferred_names=KOF_PREFERRED_NAMES,
        keywords=KOF_KEYWORDS,
        label="KOF Job Tracker",
    )
    wea_path = _pick_candidate(
        candidates=candidates,
        preferred_names=WEA_PREFERRED_NAMES,
        keywords=WEA_KEYWORDS,
        label="SECO WEA",
        excluded={kof_path},
    )
    return {"job_tracker": kof_path, "wea": wea_path}


def _detect_date_column(columns: Iterable[object]) -> object:
    for column in columns:
        token = _normalize_label(column)
        if "date" in token or "datum" in token:
            return column
    raise ValueError("Could not detect a date column in the KOF file.")


def _detect_job_tracker_column(frame: pd.DataFrame, date_column: object) -> object:
    scored: list[tuple[int, object]] = []

    for column in frame.columns:
        if column == date_column:
            continue

        token = _normalize_label(column)
        score = 0
        if "jobtracker" in token:
            score += 3
        if "job" in token and "tracker" in token:
            score += 2
        if "idx" in token or "index" in token:
            score += 1

        numeric_share = pd.to_numeric(frame[column], errors="coerce").notna().mean()
        if numeric_share >= 0.8:
            score += 1

        if score > 0:
            scored.append((score, column))

    if scored:
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[0][1]

    numeric_candidates = [
        column
        for column in frame.columns
        if column != date_column and pd.to_numeric(frame[column], errors="coerce").notna().mean() >= 0.8
    ]
    if numeric_candidates:
        return numeric_candidates[0]

    raise ValueError("Could not detect the Job Tracker value column in the KOF file.")


def load_kof_job_tracker(path: Path) -> pd.DataFrame:
    frame = pd.read_excel(path, sheet_name=0, engine="openpyxl").dropna(how="all")
    if frame.empty:
        raise ValueError(f"The KOF workbook is empty: {path}")

    date_column = _detect_date_column(frame.columns)
    value_column = _detect_job_tracker_column(frame, date_column)

    data = frame[[date_column, value_column]].copy()
    data.columns = ["date", "job_tracker"]
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["job_tracker"] = pd.to_numeric(data["job_tracker"], errors="coerce")
    data = (
        data.dropna(subset=["date", "job_tracker"])
        .drop_duplicates(subset="date")
        .sort_values("date")
        .reset_index(drop=True)
    )

    if data.empty:
        raise ValueError(f"No valid KOF observations could be parsed from {path}")

    return data


def infer_reference_weekday(dates: pd.Series, default: int = 5) -> int:
    parsed_dates = pd.to_datetime(dates, errors="coerce").dropna()
    if parsed_dates.empty:
        return default

    weekdays = parsed_dates.dt.isocalendar().day
    mode = weekdays.mode()
    return int(mode.iloc[0]) if not mode.empty else default


def _detect_wea_sheet(sheet_names: list[str]) -> str:
    ranked = sorted(
        sheet_names,
        key=lambda name: ("data" in _normalize_label(name), _normalize_label(name)),
        reverse=True,
    )
    return ranked[0]


def _coerce_year(value: object) -> int | None:
    if pd.isna(value):
        return None
    try:
        year = int(float(value))
    except (TypeError, ValueError):
        return None
    return year if 1900 <= year <= 2100 else None


def _parse_iso_week(value: object) -> int | None:
    if pd.isna(value):
        return None
    match = re.search(r"(\d{1,2})", str(value))
    if not match:
        return None
    week = int(match.group(1))
    return week if 1 <= week <= 53 else None


def _is_numeric(value: object) -> bool:
    return pd.notna(pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0])


def _detect_wea_block(raw: pd.DataFrame) -> tuple[int, int, int, int]:
    max_scan_rows = min(len(raw), 80)
    max_scan_cols = max(raw.shape[1] - 2, 0)
    best_score = -1
    best_guess: tuple[int, int, int, int] | None = None

    for row_idx in range(max_scan_rows):
        for col_idx in range(max_scan_cols):
            score = 0
            for offset in range(6):
                probe_row = row_idx + offset
                if probe_row >= len(raw):
                    break
                year_value = _coerce_year(raw.iat[probe_row, col_idx])
                week_value = _parse_iso_week(raw.iat[probe_row, col_idx + 1])
                value_ok = _is_numeric(raw.iat[probe_row, col_idx + 2])
                if year_value is not None and week_value is not None and value_ok:
                    score += 1

            if score > best_score:
                best_score = score
                best_guess = (row_idx, col_idx, col_idx + 1, col_idx + 2)

            if score >= 4:
                return row_idx, col_idx, col_idx + 1, col_idx + 2

    raise ValueError(
        f"Could not detect the weekly WEA data block. Best detection score was {best_score} at {best_guess}."
    )


def load_wea_series(path: Path, reference_weekday: int = 5) -> pd.DataFrame:
    workbook = pd.ExcelFile(path, engine="openpyxl")
    sheet_name = _detect_wea_sheet(workbook.sheet_names)
    raw = pd.read_excel(path, sheet_name=sheet_name, header=None, engine="openpyxl")

    if raw.empty:
        raise ValueError(f"The WEA workbook is empty: {path}")

    start_row, year_col, week_col, value_col = _detect_wea_block(raw)
    data = raw.loc[start_row:, [year_col, week_col, value_col]].copy()
    data.columns = ["year", "iso_week_token", "wea"]

    data["year"] = data["year"].apply(_coerce_year)
    data["iso_week"] = data["iso_week_token"].apply(_parse_iso_week)
    data["wea"] = pd.to_numeric(data["wea"], errors="coerce")
    data = data.dropna(subset=["year", "iso_week", "wea"]).copy()
    data["year"] = data["year"].astype(int)
    data["iso_week"] = data["iso_week"].astype(int)

    dates = []
    for row in data.itertuples(index=False):
        try:
            dates.append(pd.Timestamp(date.fromisocalendar(int(row.year), int(row.iso_week), reference_weekday)))
        except ValueError:
            dates.append(pd.NaT)

    data["date"] = dates
    data = (
        data.dropna(subset=["date"])
        .loc[:, ["date", "wea"]]
        .drop_duplicates(subset="date")
        .sort_values("date")
        .reset_index(drop=True)
    )

    if data.empty:
        raise ValueError(f"No valid WEA observations could be parsed from {path}")

    return data
