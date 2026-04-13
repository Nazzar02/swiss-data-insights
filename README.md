# Swiss Data Insights

`Swiss Data Insights` is a public repository for small, portfolio-ready analyses built from Swiss public datasets.

The repository is designed as a collection of focused mini projects with:

- clear public data sources
- lightweight, reproducible Python pipelines
- polished visual outputs suitable for publishing
- shared brand and asset files reused across projects

## Repository structure

```text
brand/
assets/
projects/
  swiss_hiring_lead_lag/
  swiss_ai_hiring_intensity/
src/
```

- `brand/` stores shared visual direction and references.
- `assets/` stores shared reusable visual assets.
- `projects/` stores standalone analysis projects.
- `src/main.py` currently forwards to the lead-lag project for convenience.

## Projects

### `projects/swiss_hiring_lead_lag`

This project studies whether Swiss weekly economic activity appears to lead hiring demand by a few weeks, using the SECO Weekly Economic Activity indicator and the KOF Swiss Job Tracker.

Tracked showcase outputs:

- `projects/swiss_hiring_lead_lag/outputs/final_figure_en.png`
- `projects/swiss_hiring_lead_lag/outputs/final_figure_en.svg`
- `projects/swiss_hiring_lead_lag/outputs/figure_finale_fr.png`
- `projects/swiss_hiring_lead_lag/outputs/figure_finale_fr.svg`

### `projects/swiss_ai_hiring_intensity`

This project maps AI hiring intensity by Swiss canton using public Swiss data and a normalized score based on AI job postings per 10,000 canton jobs. It also adds a proxy-sector composition view for selected hubs.

Tracked showcase outputs:

- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_visibility_map.png`
- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_hub_breakdown.png`
- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_canton_final.csv`
- `projects/swiss_ai_hiring_intensity/outputs/swiss_ai_hubs_final.csv`

## Public data and reproducibility

Each project folder contains its own README and `requirements.txt`.

- `projects/swiss_hiring_lead_lag` relies on public source downloads placed locally in `data/`
- `projects/swiss_ai_hiring_intensity` tracks a curated set of small public input files needed to reproduce the published outputs

Large raw backups, local virtual environments, caches, and OS-specific files are intentionally not tracked.

## Run locally

From the repository root:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Lead-lag project:

```bash
pip install -r projects/swiss_hiring_lead_lag/requirements.txt
python src/main.py
```

Swiss AI hiring intensity project:

```bash
pip install -r projects/swiss_ai_hiring_intensity/requirements.txt
python projects/swiss_ai_hiring_intensity/src/main.py
```
