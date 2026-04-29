# Swiss Cross-Border Worker Flows Video

V2 of a short vertical HyperFrames-style data video on cross-border worker flows into Switzerland. It keeps the V1 visual language: a real swisstopo canton map, dark editorial background, thin borders, glowing active cantons, and animated flow arcs.

## Structure

```text
data/raw/
  px-x-0302010000_105_20260429-114936-small.json
  08_swissboundaries3d_2026-01_2056_5728.gdb.zip
  px-x-0602010000_101.px
data/processed/
src/
video/
exports/
```

## Install

```powershell
python -m pip install -r requirements.txt
python -m pip install imageio imageio-ffmpeg
```

The render fallback uses Node.js and Playwright. HyperFrames CLI can be used when available.

## Raw Inputs

Drop the three raw files anywhere in the project root or `data/raw/`:

- OFS cross-border commuters JSON: `px-x-0302010000_105_20260429-114936-small.json`
- swisstopo map archive: `08_swissboundaries3d_2026-01_2056_5728.gdb.zip`
- OFS STATENT jobs file: `px-x-0602010000_101.px`

Do not use `px-x-0602010000_103.px` for this video; it is too granular for the total cantonal jobs denominator.

Inspect inputs:

```powershell
python src/inspect_inputs.py
```

## Prepare Data

```powershell
python src/prepare_data.py
```

Generated files:

```text
data/processed/canton_totals_latest.csv
data/processed/country_to_canton_flows_latest.csv
data/processed/canton_flows_latest.csv
data/processed/cantonal_jobs_latest.csv
data/processed/canton_relative_shares_latest.csv
data/processed/geneva_relative_share_timeseries.csv
```

The commuter data uses the latest available quarter, total sex, total economic division, and excludes the national `Suisse` total from canton rankings. Country-to-canton flows exclude the residence-country total.

STATENT uses `px-x-0602010000_101.px`, latest available year, total economic division, and observation unit jobs / emplois / Beschaeftigte. It deliberately uses jobs rather than full-time equivalents because the numerator counts workers.

The relative share is an approximate structural indicator:

```text
latest quarterly cross-border workers / latest annual STATENT jobs
```

The numerator and denominator are not perfectly synchronized.

The Geneva trend stops at the latest available STATENT denominator year in this pipeline, currently 2023. It is not extended to 2024 or 2025 because no matching official cantonal jobs denominator is available here.

## Prepare Map

```powershell
python src/prepare_map.py
```

Generated files:

```text
data/processed/cantons_2026.geojson
data/processed/cantons_2026_simplified.geojson
data/processed/flow_points.json
```

The map pipeline reads swisstopo swissBOUNDARIES3D 2026, extracts `TLM_KANTONSGEBIET`, reprojects to WGS84, preserves canton names and abbreviations, and creates clean flow target points from the real canton geometry.

## Tracked and Untracked Files

This repository tracks the source code, documentation, final showcase exports, small processed CSV/JSON files, and the simplified video-ready canton GeoJSON needed for local preview.

The raw OFS and swisstopo downloads, extracted geodatabase folders, temporary render frames, and the high-quality `data/processed/cantons_2026.geojson` file are intentionally not tracked. Regenerate them locally with the preparation scripts when needed.

## Preview

HyperFrames CLI, if available:

```powershell
npx hyperframes preview video --port 3037
```

Fallback static server:

```powershell
python -m http.server 3037
```

Open:

```text
http://127.0.0.1:3037/video/index.html
```

## Render

HyperFrames CLI, if available:

```powershell
npx hyperframes render video --output exports/swiss_cross_border_flows_v2.mp4 --fps 24 --quality high
```

Codex/Playwright fallback:

```powershell
$env:NODE_PATH="C:\Users\enzoc\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules"
$env:FPS="24"
node video/render_frames.mjs
python src/encode_video.py --fps 24 --output exports/swiss_cross_border_flows_v2.mp4
```

## Sources

See `sources.json`.

Video sources include OFS cross-border commuter statistics, OFS STATENT 101, and swisstopo swissBOUNDARIES3D 2026. OCSTAT and KOF are documented as contextual references only.

According to KOF, Switzerland could face a labour market gap of around 400,000 workers over the next ten years. This figure is used as macro labour shortage context, not as a direct forecast of cross border workers.
