from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

FOCBS_2024_REPORT = "https://www.bazg.admin.ch/dam/en/sd-web/1TnZbTRz4WOh/912.5-02_jb_2024_1.1_en.pdf"
FOCBS_2025_RELEASE = "https://www.bazg.admin.ch/en/press-releases-foreign-trade-statistics"
SWISSIMPEX = "https://www.bazg.admin.ch/en/swiss-foreign-trade-statistics-database-opendata"
OPENDATA_CPA = "https://opendata.swiss/de/dataset/waren-aussenhandel-nach-cpa6-land"
NATURAL_EARTH = "https://www.naturalearthdata.com/downloads/110m-cultural-vectors/"

DATA_DEFINITION = (
    "Business cycle total / Total 1 goods exports, excluding gold bars and other "
    "precious metals, coins, precious stones and gems, works of art and antiques. "
    "This definition is used by the FOCBS 2024 annual report top-market and "
    "product-group tables and best represents real goods specialization for this MVP."
)

PARTNERS_2024 = [
    (1, "United States", "USA", 37.0902, -95.7129, 52659, 18.6, 7.9),
    (2, "Germany", "DEU", 51.1657, 10.4515, 41635, 14.7, -2.3),
    (3, "Slovenia", "SVN", 46.1512, 14.9955, 26393, 9.3, 68.3),
    (4, "Italy", "ITA", 41.8719, 12.5674, 20414, 7.2, -3.2),
    (5, "China", "CHN", 35.8617, 104.1954, 16222, 5.7, 5.6),
    (6, "France", "FRA", 46.2276, 2.2137, 13536, 4.8, -5.4),
    (7, "United Kingdom", "GBR", 55.3781, -3.4360, 8349, 3.0, -2.0),
    (8, "Japan", "JPN", 36.2048, 138.2529, 8084, 2.9, 6.2),
    (9, "Spain", "ESP", 40.4637, -3.7492, 6756, 2.4, -12.0),
    (10, "Austria", "AUT", 47.5162, 14.5501, 6667, 2.4, -15.8),
    (11, "Netherlands", "NLD", 52.1326, 5.2913, 6079, 2.1, -2.1),
    (12, "Belgium", "BEL", 50.5039, 4.4699, 4717, 1.7, -4.6),
    (13, "Hong Kong", "HKG", 22.3193, 114.1694, 4382, 1.5, -21.7),
    (14, "Canada", "CAN", 56.1304, -106.3468, 3531, 1.2, -8.1),
    (15, "Singapore", "SGP", 1.3521, 103.8198, 3480, 1.2, -37.7),
]

SECTOR_TOTALS_2024 = [
    ("chem_pharma", "Chemicals and pharmaceuticals", 149058, 52.7, 10.0),
    ("machines_electronics", "Machines and electronics", 32074, 11.3, -2.7),
    ("watches", "Watches", 25993, 9.2, -2.8),
    ("precision_instruments", "Precision instruments", 17395, 6.1, -2.0),
]

SECTOR_MARKETS_2024 = [
    ("chem_pharma", "Chemicals and pharmaceuticals", "United States", "USA", 1, 33650, 22.6),
    ("chem_pharma", "Chemicals and pharmaceuticals", "Slovenia", "SVN", 2, 26197, 17.6),
    ("chem_pharma", "Chemicals and pharmaceuticals", "Germany", "DEU", 3, 16619, 11.1),
    ("chem_pharma", "Chemicals and pharmaceuticals", "Italy", "ITA", 4, 11802, 7.9),
    ("chem_pharma", "Chemicals and pharmaceuticals", "China", "CHN", 5, 7315, 4.9),
    ("machines_electronics", "Machines and electronics", "Germany", "DEU", 1, 7264, 22.6),
    ("machines_electronics", "Machines and electronics", "United States", "USA", 2, 4331, 13.5),
    ("machines_electronics", "Machines and electronics", "China", "CHN", 3, 2641, 8.2),
    ("machines_electronics", "Machines and electronics", "France", "FRA", 4, 1554, 4.8),
    ("machines_electronics", "Machines and electronics", "Italy", "ITA", 5, 1382, 4.3),
    ("machines_electronics", "Machines and electronics", "United Kingdom", "GBR", 6, 1084, 3.4),
    ("machines_electronics", "Machines and electronics", "Austria", "AUT", 7, 979, 3.1),
    ("machines_electronics", "Machines and electronics", "Netherlands", "NLD", 8, 897, 2.8),
    ("watches", "Watches", "United States", "USA", 1, 4373, 16.8),
    ("watches", "Watches", "China", "CHN", 2, 2053, 7.9),
    ("watches", "Watches", "Japan", "JPN", 3, 1965, 7.6),
    ("watches", "Watches", "Hong Kong", "HKG", 4, 1915, 7.4),
    ("watches", "Watches", "United Kingdom", "GBR", 5, 1716, 6.6),
    ("precision_instruments", "Precision instruments", "United States", "USA", 1, 3802, 21.9),
    ("precision_instruments", "Precision instruments", "Germany", "DEU", 2, 3066, 17.6),
    ("precision_instruments", "Precision instruments", "Netherlands", "NLD", 3, 1812, 10.4),
    ("precision_instruments", "Precision instruments", "China", "CHN", 4, 1457, 8.4),
    ("precision_instruments", "Precision instruments", "France", "FRA", 5, 724, 4.2),
    ("precision_instruments", "Precision instruments", "Belgium", "BEL", 6, 722, 4.2),
    ("precision_instruments", "Precision instruments", "Italy", "ITA", 7, 614, 3.5),
    ("precision_instruments", "Precision instruments", "Japan", "JPN", 8, 490, 2.8),
    ("precision_instruments", "Precision instruments", "United Kingdom", "GBR", 9, 412, 2.4),
]

SECTOR_COLORS = {
    "chem_pharma": "#73E2FF",
    "watches": "#F5C15B",
    "machines_electronics": "#9BE58A",
    "precision_instruments": "#D8B4FE",
    "other": "#56646D",
}


def build_partners() -> pd.DataFrame:
    df = pd.DataFrame(
        PARTNERS_2024,
        columns=[
            "rank",
            "partner_country",
            "partner_iso3",
            "partner_lat",
            "partner_lon",
            "exports_chf_mn",
            "share_pct",
            "change_pct",
        ],
    )
    sector_df = build_partner_sectors()
    primary = (
        sector_df.sort_values(["partner_iso3", "exports_chf_mn"], ascending=[True, False])
        .drop_duplicates("partner_iso3")
        .set_index("partner_iso3")["sector_code"]
    )
    df["year"] = 2024
    df["line_width"] = (2.0 + (df["exports_chf_mn"] / df["exports_chf_mn"].max()) * 7.0).round(2)
    df["label_priority"] = df["rank"].map(lambda rank: 1 if rank <= 5 else 2 if rank <= 10 else 3)
    df["primary_sector_code"] = df["partner_iso3"].map(primary).fillna("other")
    df["primary_sector_color"] = df["primary_sector_code"].map(SECTOR_COLORS)
    df["source_table"] = "FOCBS annual report 2024, Exports: Switzerland's top 15 markets in 2024"
    return df[
        [
            "year",
            "rank",
            "partner_country",
            "partner_iso3",
            "partner_lat",
            "partner_lon",
            "exports_chf_mn",
            "share_pct",
            "change_pct",
            "line_width",
            "label_priority",
            "primary_sector_code",
            "primary_sector_color",
            "source_table",
        ]
    ]


def build_partner_sectors() -> pd.DataFrame:
    totals = {code: total for code, _, total, _, _ in SECTOR_TOTALS_2024}
    top15_iso = {row[2] for row in PARTNERS_2024}
    rows = [row for row in SECTOR_MARKETS_2024 if row[3] in top15_iso]
    df = pd.DataFrame(
        rows,
        columns=[
            "sector_code",
            "sector_name",
            "partner_country",
            "partner_iso3",
            "sector_partner_rank",
            "exports_chf_mn",
            "sector_share_pct",
        ],
    )
    df["year"] = 2024
    df["sector_total_chf_mn"] = df["sector_code"].map(totals)
    df["sector_color"] = df["sector_code"].map(SECTOR_COLORS)
    df["source_scope"] = (
        "Reported top sector-market rows from FOCBS 2024 annual report, filtered to countries in the top-15 export-market table. "
        "This is not a complete country-by-sector decomposition."
    )
    df["source_table"] = df["sector_name"].map(
        lambda name: f"FOCBS annual report 2024, {name}: top sales markets"
    )
    return df[
        [
            "year",
            "partner_country",
            "partner_iso3",
            "sector_code",
            "sector_name",
            "exports_chf_mn",
            "sector_partner_rank",
            "sector_share_pct",
            "sector_total_chf_mn",
            "sector_color",
            "source_scope",
            "source_table",
        ]
    ]


def build_summary() -> dict:
    return {
        "project_title": "Small Country, Global Exports",
        "headline": {
            "year": 2025,
            "label": "Swiss exports reached CHF 287.0B in 2025",
            "exports_chf_bn": 287.0,
            "source": "FOCBS press release, 29 January 2026: 2025 exports hit a new record",
        },
        "sector_reveal": {
            "year": 2024,
            "label": "Chemicals and pharmaceuticals accounted for 52.7% of Swiss exports in 2024",
            "sector_code": "chem_pharma",
            "share_pct": 52.7,
            "exports_chf_bn": 149.058,
            "source": "FOCBS annual report 2024, Exports by selected product groups",
        },
        "sector_totals_2024": [
            {
                "sector_code": code,
                "sector_name": name,
                "exports_chf_mn": value,
                "share_pct": share,
                "change_pct": change,
                "color": SECTOR_COLORS[code],
            }
            for code, name, value, share, change in SECTOR_TOTALS_2024
        ],
        "partner_data_year": 2024,
        "partner_count": 15,
        "data_definition": DATA_DEFINITION,
        "limitations": [
            "The 2025 headline total and 2024 sector composition are intentionally separated.",
            "Partner-sector rows are top-market rows reported in the annual report, not a full CPA6 extract.",
            "Natural Earth 110m geometry is used for visual context and is not for analytical boundary work.",
        ],
        "sources": {
            "focbs_2024_annual_report": FOCBS_2024_REPORT,
            "focbs_2025_press_release": FOCBS_2025_RELEASE,
            "swissimpex_dashboard": SWISSIMPEX,
            "opendata_cpa6_country_dataset": OPENDATA_CPA,
            "natural_earth_110m": NATURAL_EARTH,
        },
    }


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    build_partners().to_csv(PROCESSED / "export_partners_top15.csv", index=False)
    build_partner_sectors().to_csv(PROCESSED / "export_partner_sectors_top15.csv", index=False)
    (PROCESSED / "summary_metrics.json").write_text(
        json.dumps(build_summary(), indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
