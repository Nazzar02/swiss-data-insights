from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

RAW_AI_JOBS_PATH = DATA_DIR / "02_hslu_ai_jobs_by_canton_2025.csv"
RAW_SIZE_CLASS_PATH = DATA_DIR / "03_ofs_canton_size_class_2023.csv"
RAW_DIVISION_PATH = DATA_DIR / "04_ofs_canton_division_2023.csv"
REFERENCE_CANTON_OUTPUT_PATH = DATA_DIR / "05_swiss_ai_intensity_by_canton_v1.csv"
REFERENCE_HUB_OUTPUT_PATH = DATA_DIR / "06_swiss_ai_selected_hubs_enriched.csv"
GEOJSON_PATH = DATA_DIR / "07_swiss_cantons_2026.geojson"

FINAL_CANTON_TABLE_PATH = OUTPUTS_DIR / "swiss_ai_canton_final.csv"
FINAL_HUB_TABLE_PATH = OUTPUTS_DIR / "swiss_ai_hubs_final.csv"
MAIN_FIGURE_PATH = OUTPUTS_DIR / "swiss_ai_visibility_map.png"
HUB_FIGURE_PATH = OUTPUTS_DIR / "swiss_ai_hub_breakdown.png"
QC_SUMMARY_PATH = OUTPUTS_DIR / "qc_summary.json"
RUN_MANIFEST_PATH = OUTPUTS_DIR / "run_manifest.json"

CANTON_ABBR_TO_CANONICAL = {
    "AG": "Aargau",
    "AI": "Appenzell Innerrhoden",
    "AR": "Appenzell Ausserrhoden",
    "BE": "Bern / Berne",
    "BL": "Basel-Landschaft",
    "BS": "Basel-Stadt",
    "FR": "Fribourg / Freiburg",
    "GE": "Gen\u00e8ve",
    "GL": "Glarus",
    "GR": "Graub\u00fcnden / Grigioni / Grischun",
    "JU": "Jura",
    "LU": "Luzern",
    "NE": "Neuch\u00e2tel",
    "NW": "Nidwalden",
    "OW": "Obwalden",
    "SG": "St. Gallen",
    "SH": "Schaffhausen",
    "SO": "Solothurn",
    "SZ": "Schwyz",
    "TG": "Thurgau",
    "TI": "Ticino",
    "UR": "Uri",
    "VD": "Vaud",
    "VS": "Valais / Wallis",
    "ZG": "Zug",
    "ZH": "Z\u00fcrich",
}

HUB_CANTON_ABBRS = ["ZH", "GE", "VD", "BS", "ZG"]

PROXY_SECTOR_CODES = {
    "it_jobs": ["61", "62", "63"],
    "finance_jobs": ["64", "65", "66"],
    "research_education_jobs": ["72", "85"],
    "pharma_chemicals_jobs": ["20", "21"],
    "consulting_jobs": ["69", "70", "71", "74"],
}

PROXY_SECTOR_DISPLAY = {
    "it_jobs": "IT",
    "finance_jobs": "Finance",
    "research_education_jobs": "Research_Education",
    "pharma_chemicals_jobs": "Pharma_Chemicals",
    "consulting_jobs": "Consulting",
}
