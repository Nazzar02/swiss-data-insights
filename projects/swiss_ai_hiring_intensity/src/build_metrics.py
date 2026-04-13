from __future__ import annotations

from datetime import UTC, datetime

import numpy as np
import pandas as pd

from config import (
    FINAL_CANTON_TABLE_PATH,
    FINAL_HUB_TABLE_PATH,
    HUB_CANTON_ABBRS,
    PROXY_SECTOR_CODES,
    PROXY_SECTOR_DISPLAY,
    QC_SUMMARY_PATH,
    RUN_MANIFEST_PATH,
)
from load_data import ProjectData
from utils import round_for_export, write_json


def build_canton_table(data: ProjectData) -> pd.DataFrame:
    frame = data.ai_jobs.merge(
        data.size_totals,
        on=["canton_abbr", "canton"],
        how="inner",
        validate="one_to_one",
    )
    frame["ai_per_10000_total_jobs"] = (
        frame["ai_job_postings"] / frame["total_jobs"] * 10000
    )
    frame = frame.sort_values(
        ["ai_per_10000_total_jobs", "ai_job_postings"],
        ascending=[False, False],
    ).reset_index(drop=True)
    return frame[
        [
            "canton_abbr",
            "canton",
            "ai_job_postings",
            "total_jobs",
            "total_establishments",
            "ai_per_10000_total_jobs",
        ]
    ]


def build_proxy_sector_table(data: ProjectData) -> pd.DataFrame:
    sector_lookup = {
        division_code: sector_name
        for sector_name, division_codes in PROXY_SECTOR_CODES.items()
        for division_code in division_codes
    }
    filtered = data.division_jobs.loc[
        data.division_jobs["division_code"].isin(sector_lookup)
    ].copy()
    filtered["proxy_sector"] = filtered["division_code"].map(sector_lookup)
    pivot = (
        filtered.groupby(["canton_abbr", "canton", "proxy_sector"], as_index=False)["jobs"]
        .sum()
        .pivot(
            index=["canton_abbr", "canton"],
            columns="proxy_sector",
            values="jobs",
        )
        .fillna(0.0)
        .reset_index()
    )
    for column in PROXY_SECTOR_CODES:
        if column not in pivot.columns:
            pivot[column] = 0.0
    ordered_columns = ["canton_abbr", "canton", *PROXY_SECTOR_CODES.keys()]
    return pivot[ordered_columns]


def build_hub_table(canton_table: pd.DataFrame, proxy_sector_table: pd.DataFrame) -> pd.DataFrame:
    hub_table = canton_table.loc[canton_table["canton_abbr"].isin(HUB_CANTON_ABBRS)].copy()
    hub_table = hub_table.merge(
        proxy_sector_table,
        on=["canton_abbr", "canton"],
        how="left",
        validate="one_to_one",
    )
    sector_columns = list(PROXY_SECTOR_CODES.keys())
    hub_table[sector_columns] = hub_table[sector_columns].fillna(0.0)
    hub_table["selected_sector_jobs"] = hub_table[sector_columns].sum(axis=1)

    share_columns: list[str] = []
    for sector_column in sector_columns:
        share_column = sector_column.replace("_jobs", "_share")
        hub_table[share_column] = np.where(
            hub_table["selected_sector_jobs"] > 0,
            hub_table[sector_column] / hub_table["selected_sector_jobs"] * 100,
            0.0,
        )
        share_columns.append(share_column)

    largest_sector_source = hub_table[share_columns].idxmax(axis=1)
    hub_table["largest_proxy_sector"] = largest_sector_source.map(
        lambda col: PROXY_SECTOR_DISPLAY[col.replace("_share", "_jobs")]
    )

    hub_table = hub_table.sort_values(
        ["ai_per_10000_total_jobs", "ai_job_postings"],
        ascending=[False, False],
    ).reset_index(drop=True)
    return hub_table[
        [
            "canton_abbr",
            "canton",
            "ai_job_postings",
            "total_jobs",
            "total_establishments",
            "ai_per_10000_total_jobs",
            *sector_columns,
            *share_columns,
            "largest_proxy_sector",
        ]
    ]


def export_tables(canton_table: pd.DataFrame, hub_table: pd.DataFrame) -> list[str]:
    canton_export = round_for_export(
        canton_table[
            [
                "canton",
                "ai_job_postings",
                "total_jobs",
                "ai_per_10000_total_jobs",
            ]
        ]
    )
    hub_export = round_for_export(
        hub_table[
            [
                "canton",
                "ai_job_postings",
                "total_jobs",
                "ai_per_10000_total_jobs",
                "it_jobs",
                "finance_jobs",
                "research_education_jobs",
                "pharma_chemicals_jobs",
                "consulting_jobs",
                "it_share",
                "finance_share",
                "research_education_share",
                "pharma_chemicals_share",
                "consulting_share",
                "largest_proxy_sector",
            ]
        ]
    )
    canton_export.to_csv(FINAL_CANTON_TABLE_PATH, index=False, encoding="utf-8-sig")
    hub_export.to_csv(FINAL_HUB_TABLE_PATH, index=False, encoding="utf-8-sig")
    return [str(FINAL_CANTON_TABLE_PATH), str(FINAL_HUB_TABLE_PATH)]


def build_qc_summary(
    canton_table: pd.DataFrame,
    hub_table: pd.DataFrame,
    data: ProjectData,
) -> dict:
    reference_canton = data.reference_canton_output.rename(
        columns={
            "canton_ofs": "canton",
            "etablissements": "total_establishments",
            "emplois": "total_jobs",
            "ai_per_10000_jobs": "ai_per_10000_total_jobs_reference",
        }
    )
    canton_compare = canton_table.merge(
        reference_canton[
            [
                "canton_abbr",
                "ai_job_postings",
                "total_jobs",
                "total_establishments",
                "ai_per_10000_total_jobs_reference",
            ]
        ],
        on="canton_abbr",
        how="left",
        validate="one_to_one",
    )
    canton_compare["score_abs_diff"] = (
        canton_compare["ai_per_10000_total_jobs"]
        - canton_compare["ai_per_10000_total_jobs_reference"]
    ).abs()

    reference_hubs = data.reference_hub_output.rename(
        columns={
            "IT": "it_jobs",
            "Finance": "finance_jobs",
            "Research_Education": "research_education_jobs",
            "Pharma_Chemicals": "pharma_chemicals_jobs",
            "Consulting": "consulting_jobs",
            "IT_share_of_selected_sectors_pct": "it_share_reference",
            "Finance_share_of_selected_sectors_pct": "finance_share_reference",
            "Research_Education_share_of_selected_sectors_pct": "research_education_share_reference",
            "Pharma_Chemicals_share_of_selected_sectors_pct": "pharma_chemicals_share_reference",
            "Consulting_share_of_selected_sectors_pct": "consulting_share_reference",
        }
    )
    hub_compare = hub_table.merge(
        reference_hubs[
            [
                "canton_abbr",
                "ai_per_10000_total_jobs",
                "it_jobs",
                "finance_jobs",
                "research_education_jobs",
                "pharma_chemicals_jobs",
                "consulting_jobs",
                "it_share_reference",
                "finance_share_reference",
                "research_education_share_reference",
                "pharma_chemicals_share_reference",
                "consulting_share_reference",
            ]
        ].rename(
            columns={
                "ai_per_10000_total_jobs": "ai_per_10000_total_jobs_reference",
                "it_jobs": "it_jobs_reference",
                "finance_jobs": "finance_jobs_reference",
                "research_education_jobs": "research_education_jobs_reference",
                "pharma_chemicals_jobs": "pharma_chemicals_jobs_reference",
                "consulting_jobs": "consulting_jobs_reference",
            }
        ),
        on="canton_abbr",
        how="left",
        validate="one_to_one",
    )
    share_column_pairs = [
        ("it_share", "it_share_reference"),
        ("finance_share", "finance_share_reference"),
        ("research_education_share", "research_education_share_reference"),
        ("pharma_chemicals_share", "pharma_chemicals_share_reference"),
        ("consulting_share", "consulting_share_reference"),
    ]
    max_share_diff = max(
        (
            (hub_compare[left] - hub_compare[right]).abs().max()
            for left, right in share_column_pairs
        ),
        default=0.0,
    )

    summary = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "input_checks": {
            "ai_job_rows": int(data.ai_jobs.shape[0]),
            "size_total_rows": int(data.size_totals.shape[0]),
            "division_rows": int(data.division_jobs.shape[0]),
            "shape_features": int(data.canton_shapes.shape[0]),
        },
        "reference_validation": {
            "canton_table_rows": int(canton_table.shape[0]),
            "hub_table_rows": int(hub_table.shape[0]),
            "max_canton_score_abs_diff_vs_05": float(canton_compare["score_abs_diff"].max()),
            "max_hub_share_abs_diff_vs_06": float(max_share_diff),
        },
    }
    write_json(QC_SUMMARY_PATH, summary)
    return summary


def write_run_manifest(created_paths: list[str], qc_summary: dict) -> None:
    manifest = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "created_files": created_paths,
        "qc_summary_path": str(QC_SUMMARY_PATH),
        "reference_validation": qc_summary["reference_validation"],
    }
    write_json(RUN_MANIFEST_PATH, manifest)
