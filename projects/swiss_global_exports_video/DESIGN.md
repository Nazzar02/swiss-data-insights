# Small Country, Global Exports - Design

## Goal

Create a premium 30-40 second LinkedIn data video showing Switzerland as a geographically small country with a large, specialized export network.

## Source Claims

- Opening headline: Swiss exports reached CHF 287.0B in 2025, from the FOCBS 2025 foreign trade press release.
- Sector reveal: chemicals and pharmaceuticals accounted for 52.7% of Swiss exports in 2024, from the FOCBS 2024 annual report.
- Partner flows: use the FOCBS 2024 annual report top 15 export markets table, because the 2024 annual report provides a compact audited partner table and sector tables suitable for the MVP.
- Definition: the visual uses the business cycle total / Total 1 export concept from the FOCBS annual report tables, excluding gold bars and other precious metals, coins, precious stones and gems, works of art and antiques. The README must document this explicitly.

## Visual Identity

Premium macro finance data video: dark world map, precise editorial typography, Switzerland as a glowing hub, animated export arcs, restrained country labels, and one strong sector reveal.

Colors:

- Background: `#080B0E`
- Map fill: `#172027`
- Country stroke: `#263640`
- Primary text: `#F6F8F8`
- Secondary text: `#AEBBC2`
- Swiss red: `#E31B23`
- Chemicals/pharma: `#73E2FF`
- Watches: `#F5C15B`
- Machines/electronics: `#9BE58A`
- Precision instruments: `#D8B4FE`
- Other/total context: `#56646D`

Typography: Inter, Arial, sans-serif. Use tabular numbers. Keep labels sparse.

## Data Files

`data/processed/export_partners_top15.csv`

- `year`
- `rank`
- `partner_country`
- `partner_iso3`
- `partner_lat`
- `partner_lon`
- `exports_chf_mn`
- `share_pct`
- `change_pct`
- `line_width`
- `label_priority`
- `primary_sector_code`
- `source_table`

`data/processed/export_partner_sectors_top15.csv`

- `year`
- `partner_country`
- `partner_iso3`
- `sector_code`
- `sector_name`
- `exports_chf_mn`
- `sector_partner_rank`
- `sector_share_pct`
- `sector_total_chf_mn`
- `source_scope`
- `source_table`

`data/processed/summary_metrics.json`

- 2025 headline metric.
- 2024 sector composition metric.
- Data-definition note.
- Source URLs.

## Storyboard

0-4s: Black map field. Switzerland ignites as a small hub. Headline: "Swiss exports reached CHF 287.0B in 2025."

4-13s: Top 15 partner arcs draw outward from Switzerland. Only top labels appear at first: USA, Germany, Slovenia, Italy, China.

13-24s: Sector colors take over the network. The map dims and the 2024 sector strip reveals: chemicals/pharma 52.7%, machines/electronics 11.3%, watches 9.2%, precision instruments 6.1%.

24-35s: Return to global flow map. Final line: "Small country. High-value specialization. Global reach." Footer lists FOCBS/BAZG, SwissImpex/opendata.swiss, Natural Earth.

## Deliverables

- Python pipeline scripts under `scripts/`.
- Processed CSV/JSON/GeoJSON under `data/processed/`.
- Poster preview at `exports/poster.png`.
- HyperFrames-compatible source under `video/`.
- Render target at `exports/swiss-global-exports.mp4` when the HyperFrames CLI is available.
- Playwright screenshots under `exports/verification/`.
- README and LinkedIn post draft.
