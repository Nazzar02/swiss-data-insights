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
  swiss_cross_border_flows_video/
  swiss_global_exports_video/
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

### `projects/swiss_cross_border_flows_video`

This project turns official Swiss public data into a short animated data story about cross-border workers entering Switzerland. It combines OFS cross-border commuter statistics, OFS STATENT employment data and swisstopo canton boundaries to show both raw commuter volumes and their relative weight in cantonal labour markets.

It includes an animated flow map, raw cross-border worker counts by canton, cross-border workers as a share of cantonal jobs, a Geneva focus scene, and final labour-shortage context based on KOF.

Tracked showcase outputs:

- `projects/swiss_cross_border_flows_video/exports/poster.png`
- `projects/swiss_cross_border_flows_video/exports/swiss_cross_border_flows_v2.mp4`
- `projects/swiss_cross_border_flows_video/exports/linkedin_caption.md`

### `projects/swiss_global_exports_video`

This project turns Swiss foreign trade public data into a short premium data video about Switzerland's global export footprint. It combines FOCBS/BAZG foreign trade figures, SwissImpex/opendata.swiss export tables, and Natural Earth map geometry to show top export partners, ranked global flows, and the 2024 sector specialization led by chemicals and pharmaceuticals.

Tracked showcase outputs:

- `projects/swiss_global_exports_video/exports/poster.png`
- `projects/swiss_global_exports_video/exports/swiss-global-exports.mp4`
- `projects/swiss_global_exports_video/LINKEDIN_POST.md`

## Public data and reproducibility

Each project folder contains its own README and `requirements.txt`.

- `projects/swiss_hiring_lead_lag` relies on public source downloads placed locally in `data/`
- `projects/swiss_ai_hiring_intensity` tracks a curated set of small public input files needed to reproduce the published outputs
- `projects/swiss_cross_border_flows_video` uses OFS cross-border commuter statistics, OFS STATENT jobs, swisstopo swissBOUNDARIES3D canton boundaries, OCSTAT Geneva context, and KOF labour shortage context
- `projects/swiss_global_exports_video` uses FOCBS/BAZG foreign trade statistics, SwissImpex/opendata.swiss export data, the FOCBS 2024 annual report sector composition, and Natural Earth world geometry

Large raw backups, map archives, extracted geodatabases, local virtual environments, caches, and temporary render files are intentionally not tracked.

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

Swiss cross-border flows video project:

```bash
pip install -r projects/swiss_cross_border_flows_video/requirements.txt
cd projects/swiss_cross_border_flows_video
python src/inspect_inputs.py
python src/prepare_data.py
python src/prepare_map.py
```

Preview the video from the project folder with HyperFrames if available, or with a local static server:

```bash
python -m http.server 3037
```

Then open `http://127.0.0.1:3037/video/index.html`. See the project README for the MP4 render workflow.

Swiss global exports video project:

```bash
cd projects/swiss_global_exports_video
pip install -r requirements.txt
python scripts/process_exports.py
python scripts/build_map_geometry.py
npm install
npx hyperframes preview
npx hyperframes render --output exports/swiss-global-exports.mp4
```
