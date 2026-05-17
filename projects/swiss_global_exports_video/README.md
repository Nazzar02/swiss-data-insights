# Small Country, Global Exports

Premium LinkedIn data video project about Switzerland's global export footprint.

## What It Shows

The video separates two official claims:

- 2025 headline: Swiss exports reached CHF 287.0B in 2025.
- 2024 sector reveal: chemicals and pharmaceuticals accounted for 52.7% of Swiss exports in 2024.

The map flows use the FOCBS 2024 annual report's top 15 Swiss export markets. The MVP intentionally avoids a full dashboard aesthetic and focuses on one macro-finance visual story: Switzerland as a small hub connected to high-value global export markets.

## Data Definition

The main export tables use the FOCBS business cycle total / Total 1 goods definition. This excludes gold bars and other precious metals, coins, precious stones and gems, works of art and antiques. This definition best represents real goods specialization for this MVP.

The partner-sector CSV is not a complete country-by-sector decomposition. It contains the top sector-market rows explicitly reported in the FOCBS 2024 annual report for chemicals/pharmaceuticals, machines/electronics, watches, and precision instruments, filtered to countries that are also in the top-15 export partner table.

## Sources

- FOCBS / BAZG 2025 press release: 2025 exports hit a new record, driven by chemicals and pharmaceuticals.
- FOCBS / BAZG annual report: Swiss foreign trade in 2024.
- SwissImpex official dashboard.
- opendata.swiss FOCBS CPA6/country datasets for reproducible future expansion.
- Natural Earth / public domain country geometry for map context.

See `sources.json` and `data/processed/summary_metrics.json` for URLs and caveats.

## Run

Use the bundled Python available in Codex, or any Python 3.11+ environment with pandas and Pillow.

```powershell
python scripts/process_exports.py
python scripts/build_map_geometry.py
python scripts/make_poster.py
```

Preview the HTML source with a static local server:

```powershell
python -m http.server 3031
```

Then open:

```text
http://localhost:3031/video/
```

Render from the project root with HyperFrames:

```powershell
npx hyperframes browser ensure
npx hyperframes lint
npx hyperframes preview
npx hyperframes render --output exports/swiss-global-exports.mp4
```

Do not pass `index.html` to the render command; this HyperFrames version expects the project directory/root.

The browser verification script validates the rendered HTML composition and captures timestamp frames in `exports/verification/`.

```powershell
npm run verify:preview
```

## Outputs

- `data/processed/export_partners_top15.csv`
- `data/processed/export_partner_sectors_top15.csv`
- `data/processed/summary_metrics.json`
- `data/processed/world_simplified.geojson`
- `exports/poster.png`
- `exports/verification/*.png`
- `exports/swiss-global-exports.mp4`

## Limitations

- The 2025 total and 2024 sector share are deliberately not mixed.
- The 2024 sector-market file uses annual-report tables, not the multi-gigabyte CPA6 opendata extract.
- Natural Earth geometry is a visual basemap, not an analytical boundary source.
