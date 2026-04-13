# Swiss Hiring Lead-Lag

This mini project studies whether Swiss weekly economic activity appears to lead hiring demand by a few weeks.

It combines the SECO Weekly Economic Activity indicator with the KOF Swiss Job Tracker and produces two portfolio-ready final charts:

- English export
- French export

## Project goal

The pipeline tests whether shifts in weekly economic activity line up more closely with hiring demand after a short delay, then visualizes the relationship with:

- a best-lag overlay
- a lag-correlation support panel
- a short 1 to 5 week illustrative nowcast

## Public data sources

- SECO WEA: [Weekly economic activity: measurement and informational content](https://www.seco.admin.ch/seco/en/home/Publikationen_Dienstleistungen/Publikationen_und_Formulare/konjunktur/wp17_weekly_economic_activity.html)
- KOF Swiss Job Tracker: [Swiss Job Tracker](https://kof.ethz.ch/en/forecasts-and-indicators/indicators/swiss-job-tracker.html)

Raw input files are intentionally not tracked in Git. Download the Excel files from the public source pages and place them in:

```text
projects/swiss_hiring_lead_lag/data/
```

The loader is tolerant to small filename differences as long as the files are the WEA and Swiss Job Tracker downloads.

## Method summary

At a high level, the project:

- loads the weekly KOF and WEA series from Excel
- aligns them on a common weekly sample
- computes Job Tracker year-over-year growth
- tests correlations for lags from 0 to 12 weeks
- selects the best lag automatically
- fits a simple interpretable regression
- uses the lag relationship to build a short illustrative nowcast
- exports final figures in English and French

## Run locally

From the repository root:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r projects/swiss_hiring_lead_lag/requirements.txt
python src/main.py
```

## Final outputs

The pipeline writes only these four deliverables:

- `projects/swiss_hiring_lead_lag/outputs/final_figure_en.png`
- `projects/swiss_hiring_lead_lag/outputs/final_figure_en.svg`
- `projects/swiss_hiring_lead_lag/outputs/figure_finale_fr.png`
- `projects/swiss_hiring_lead_lag/outputs/figure_finale_fr.svg`
