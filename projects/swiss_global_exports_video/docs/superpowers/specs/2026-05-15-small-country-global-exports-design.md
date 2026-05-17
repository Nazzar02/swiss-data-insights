# Small Country, Global Exports Design

## Approved Refinements

The opening headline uses the 2025 FOCBS number: "Swiss exports reached CHF 287.0B in 2025." The sector reveal uses the 2024 FOCBS annual report: "Chemicals and pharmaceuticals accounted for 52.7% of Swiss exports in 2024." The video must not imply the 52.7% value is a 2025 sector share.

## Data Design

The project produces two processed CSV files. `export_partners_top15.csv` contains the top 15 Swiss export markets from the FOCBS 2024 annual report. `export_partner_sectors_top15.csv` contains reported partner-sector rows from the same annual report for chemicals/pharmaceuticals, machines/electronics, watches, and precision instruments where those rows intersect the top 15 partner list.

The business-cycle total / Total 1 definition is used for the main annual export table because it best represents real goods specialization. It excludes gold bars and other precious metals, coins, precious stones and gems, works of art and antiques. This differs from general total / Total 2 tables used for enterprise characteristics; those are not used for the main video claims.

## Visual Design

The composition is a premium macro finance data video: dark world map, subtle borders, Switzerland as a glowing red-white hub, animated export arcs, sparse labels, and one sector reveal. It avoids a dashboard layout and uses a single map-led visual system.

## Implementation Plan

1. Create source and processed data directories.
2. Write a Python pipeline that exports the two CSVs and `summary_metrics.json` from source-extracted FOCBS report constants.
3. Build or download Natural Earth world geometry into a simplified video-ready GeoJSON.
4. Generate a static poster with the same data and visual language.
5. Build the HyperFrames-compatible HTML/CSS/JS video source.
6. Use Playwright screenshots to verify desktop/mobile preview frames.
7. Render the MP4 with HyperFrames if the CLI can be installed or is available locally.
8. Write README and LinkedIn post draft.
