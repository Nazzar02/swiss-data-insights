# Swiss Data Insights

`Swiss Data Insights` is a public repository for small, portfolio-ready analyses built from Swiss public datasets.

The repository is designed to grow into a collection of focused mini projects:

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
src/
```

- `brand/` stores reusable visual direction, palette notes, and brand references.
- `assets/` stores shared reusable files such as icons or illustrations.
- `projects/` stores each standalone analysis project.
- `src/main.py` is a small root runner that forwards to the current featured project for convenience.

## Current project

### `projects/swiss_hiring_lead_lag`

This first project studies whether Swiss weekly economic activity appears to lead hiring demand by a few weeks, using:

- SECO Weekly Economic Activity indicator
- KOF Swiss Job Tracker

Tracked showcase outputs:

- `projects/swiss_hiring_lead_lag/outputs/final_figure_en.png`
- `projects/swiss_hiring_lead_lag/outputs/final_figure_en.svg`
- `projects/swiss_hiring_lead_lag/outputs/figure_finale_fr.png`
- `projects/swiss_hiring_lead_lag/outputs/figure_finale_fr.svg`

## Public data sources

- SECO WEA: [Weekly economic activity: measurement and informational content](https://www.seco.admin.ch/seco/en/home/Publikationen_Dienstleistungen/Publikationen_und_Formulare/konjunktur/wp17_weekly_economic_activity.html)
- KOF Swiss Job Tracker: [Swiss Job Tracker](https://kof.ethz.ch/en/forecasts-and-indicators/indicators/swiss-job-tracker.html)

The repository does not track raw downloaded Excel files. Download the source files from the public source pages above and place them in:

```text
projects/swiss_hiring_lead_lag/data/
```

## Run locally

From the repository root:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r projects/swiss_hiring_lead_lag/requirements.txt
python src/main.py
```

This regenerates the English and French final figures inside:

```text
projects/swiss_hiring_lead_lag/outputs/
```
