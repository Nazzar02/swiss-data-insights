# Swiss AI Hiring Intensity

This mini project maps AI hiring intensity across Swiss cantons and highlights the sector mix of five selected hubs.

## Project goal

The project produces a publication-ready figure that:

- maps canton-level AI hiring intensity across Switzerland
- keeps the main score normalized by all canton jobs
- adds a proxy-sector view for Zurich, Geneva, Vaud, Basel-Stadt, and Zug

## Main metric

The main map metric is:

`ai_per_10000_total_jobs = ai_job_postings / total_jobs * 10000`

This is the core score used on the map. The five proxy sectors are used only to interpret the selected hubs and do not replace the main normalization.

## Main files

```text
projects/swiss_ai_hiring_intensity/
  data/
  outputs/
  src/
  README.md
  requirements.txt
```

- `data/` stores the curated public input files needed to reproduce the project.
- `outputs/` stores the final showcase figures and exported summary tables.
- `src/` stores the reproducible Python pipeline.

## Run locally

From the repository root:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r projects/swiss_ai_hiring_intensity/requirements.txt
python projects/swiss_ai_hiring_intensity/src/main.py
```

## Outputs

The pipeline writes:

- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_visibility_map.png`
- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_hub_breakdown.png`
- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_canton_final.csv`
- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_hubs_final.csv`

It also generates local QC metadata files in the same `outputs/` folder that are not tracked in Git.

## Public data sources

Tracked public inputs:

- `02_hslu_ai_jobs_by_canton_2025.csv`
- `03_ofs_canton_size_class_2023.csv`
- `04_ofs_canton_division_2023.csv`
- `05_swiss_ai_intensity_by_canton_v1.csv`
- `06_swiss_ai_selected_hubs_enriched.csv`
- `07_swiss_cantons_2026.geojson`

Source institutions and context:

- HSLU AI Jobs Report 2025
- OFS STATENT 2023
- provided canton geojson geometry

Large backup geometry archives, local runtime artifacts, and Codex prompt/spec files are intentionally not included in the public repository.

## Methodological caveats

- AI job postings come from the HSLU 2025 count and should be read as a visibility signal, not a full census of Swiss AI activity.
- Total canton jobs and proxy-sector jobs come from OFS 2023 data.
- The proxy-sector breakdown is interpretive only and does not replace the main score normalized by total canton jobs.
- The hub panel uses five proxy sectors: IT, Finance, Research_Education, Pharma_Chemicals, and Consulting.
