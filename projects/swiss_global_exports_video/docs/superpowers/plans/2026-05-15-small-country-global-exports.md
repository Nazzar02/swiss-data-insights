# Small Country, Global Exports Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a reproducible Swiss exports data video project with processed data, poster, HyperFrames source, verification screenshots, README, and LinkedIn draft.

**Architecture:** Python scripts produce small video-ready data assets from documented FOCBS constants and Natural Earth geometry. HyperFrames-compatible HTML/CSS/JS consumes those assets for a 1080x1350 animated map video. Verification uses browser screenshots and CLI checks where available.

**Tech Stack:** Python 3.12, pandas, Pillow, HTML, CSS, SVG, GSAP, HyperFrames, Playwright.

---

### Task 1: Data Pipeline

**Files:**
- Create: `scripts/process_exports.py`
- Create: `scripts/build_map_geometry.py`
- Create: `data/processed/export_partners_top15.csv`
- Create: `data/processed/export_partner_sectors_top15.csv`
- Create: `data/processed/summary_metrics.json`

- [x] Create source constants from FOCBS 2024 annual report and 2025 press release.
- [x] Export partner totals and partner-sector rows as separate CSVs.
- [x] Export summary metrics with source URLs and definition notes.

### Task 2: Poster

**Files:**
- Create: `scripts/make_poster.py`
- Create: `exports/poster.png`

- [x] Draw a dark 1080x1350 poster with Natural Earth geometry, Switzerland hub, top partner arcs, sector reveal, and source footer.

### Task 3: HyperFrames Source

**Files:**
- Create: `video/index.html`
- Create: `video/theme.css`
- Create: `video/scenes.js`
- Create: `video/dataLoader.js`

- [x] Build a 35-second, 1080x1350 composition with timed scenes, GSAP animation, SVG world map, arcs, labels, and sector reveal.

### Task 4: Verification And Docs

**Files:**
- Create: `README.md`
- Create: `LINKEDIN_POST.md`
- Create: `sources.json`
- Create: `exports/verification/*.png`

- [ ] Run the pipeline.
- [ ] Run syntax checks.
- [ ] Capture browser screenshots.
- [ ] Render MP4 with HyperFrames if CLI availability allows it.
