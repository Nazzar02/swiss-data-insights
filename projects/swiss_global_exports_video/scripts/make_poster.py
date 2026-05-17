from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
EXPORTS = ROOT / "exports"

W, H = 1080, 1350
BG = "#080B0E"
MAP_FILL = "#172027"
MAP_STROKE = "#263640"
TEXT = "#F6F8F8"
MUTED = "#AEBBC2"
RED = "#E31B23"
CH_LAT = 46.8182
CH_LON = 8.2275


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/Inter.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def project(lon: float, lat: float) -> tuple[float, float]:
    x = (lon + 180) / 360 * W
    y = (90 - lat) / 180 * 700 + 285
    return x, y


def draw_geometry(draw: ImageDraw.ImageDraw, world: dict) -> None:
    for feature in world["features"]:
        geom = feature["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            if not poly:
                continue
            ring = poly[0]
            pts = [project(lon, lat) for lon, lat in ring if -180 <= lon <= 180 and -90 <= lat <= 90]
            if len(pts) > 2:
                draw.polygon(pts, fill=MAP_FILL, outline=MAP_STROKE)


def bezier(p0, p1, p2, steps=80):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t**2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t**2 * p2[1]
        pts.append((x, y))
    return pts


def main() -> None:
    EXPORTS.mkdir(parents=True, exist_ok=True)
    partners = pd.read_csv(DATA / "export_partners_top15.csv")
    summary = json.loads((DATA / "summary_metrics.json").read_text(encoding="utf-8"))
    world = json.loads((DATA / "world_simplified.geojson").read_text(encoding="utf-8"))

    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    draw_geometry(gdraw, world)
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img)

    ch = project(CH_LON, CH_LAT)
    for _, row in partners.sort_values("rank", ascending=False).iterrows():
        end = project(row.partner_lon, row.partner_lat)
        dx = end[0] - ch[0]
        dy = end[1] - ch[1]
        lift = min(170, 55 + abs(dx) * 0.12)
        ctrl = (ch[0] + dx * 0.48, ch[1] + dy * 0.28 - lift)
        pts = bezier(ch, ctrl, end)
        color = row.primary_sector_color if isinstance(row.primary_sector_color, str) else "#56646D"
        draw.line(pts, fill=color, width=max(1, int(row.line_width)), joint="curve")
        label_offsets = {
            1: (8, -10),
            5: (8, -10),
            8: (8, 8),
            14: (-88, -16),
            15: (8, 8),
        }
        if row["rank"] in label_offsets:
            ox, oy = label_offsets[row["rank"]]
            draw.ellipse((end[0] - 3, end[1] - 3, end[0] + 3, end[1] + 3), fill=color)
            draw.text((end[0] + ox, end[1] + oy), row["partner_country"], fill=MUTED, font=font(20))

    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo)
    for r, a in [(58, 60), (36, 90), (16, 220)]:
        hdraw.ellipse((ch[0] - r, ch[1] - r, ch[0] + r, ch[1] + r), fill=(227, 27, 35, a))
    halo = halo.filter(ImageFilter.GaussianBlur(12))
    img = Image.alpha_composite(img.convert("RGBA"), halo)
    draw = ImageDraw.Draw(img)
    draw.ellipse((ch[0] - 7, ch[1] - 7, ch[0] + 7, ch[1] + 7), fill=TEXT)
    draw.text((ch[0] + 14, ch[1] - 16), "Switzerland", fill=TEXT, font=font(22, True))

    draw.text((64, 62), "Small Country,", fill=TEXT, font=font(68, True))
    draw.text((64, 136), "Global Exports", fill=TEXT, font=font(68, True))
    draw.text((64, 236), "Swiss exports reached", fill=MUTED, font=font(30))
    draw.text((64, 278), "CHF 287.0B", fill=TEXT, font=font(86, True))
    draw.text((64, 370), "in 2025", fill=MUTED, font=font(32))

    sector = summary["sector_reveal"]
    y = 1055
    draw.text((64, y), "2024 sector reveal", fill=MUTED, font=font(24))
    draw.text((64, y + 42), "Chemicals & pharma: 52.7%", fill=TEXT, font=font(44, True))
    x0, x1 = 64, 1016
    bar_y = y + 112
    draw.rounded_rectangle((x0, bar_y, x1, bar_y + 22), radius=8, fill="#263640")
    draw.rounded_rectangle((x0, bar_y, x0 + (x1 - x0) * sector["share_pct"] / 100, bar_y + 22), radius=8, fill="#73E2FF")
    draw.text((64, 1262), "Sources: FOCBS/BAZG annual report 2024 and 2025 press release; Natural Earth.", fill=MUTED, font=font(20))
    img.convert("RGB").save(EXPORTS / "poster.png", quality=95)


if __name__ == "__main__":
    main()
