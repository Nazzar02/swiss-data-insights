from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.offsetbox import AnnotationBbox, TextArea, VPacker
from matplotlib.patches import FancyBboxPatch

from config import HUB_FIGURE_PATH, MAIN_FIGURE_PATH
from style_tokens import TOKENS

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROBOT_PATH = PROJECT_ROOT.parents[1] / "assets" / "robot-smiling.png"

MAP_CMAP_COLORS = ["#4C4636", "#74694F", "#968667", "#C8B993", "#EFE3C5"]
HUB_MARKER_COLOR = "#9A78E3"
LOCAL_HUB_LABEL_OFFSETS = {
    "ZH": (48, 10),
    "GE": (18, -16),
    "VD": (20, 14),
    "BS": (-24, 22),
    "ZG": (52, -24),
}
SECTOR_COLORS = {
    "it_jobs": TOKENS.primary_series,
    "finance_jobs": TOKENS.secondary_series,
    "research_education_jobs": "#9A78E3",
    "pharma_chemicals_jobs": "#D974A2",
    "consulting_jobs": "#4FB8B3",
}
SECTOR_LABELS = {
    "it_jobs": "IT",
    "finance_jobs": "Finance",
    "research_education_jobs": "Research_Education",
    "pharma_chemicals_jobs": "Pharma_Chemicals",
    "consulting_jobs": "Consulting",
}
STACKED_BAR_ORDER = [
    "it_jobs",
    "finance_jobs",
    "research_education_jobs",
    "pharma_chemicals_jobs",
    "consulting_jobs",
]
STACKED_ROW_START = 0.38
STACKED_ROW_STEP = 1.38
STACKED_LABEL_X = -46.5


def _font_list(family_string: str) -> list[str]:
    return ["DejaVu Sans", "Segoe UI", "Arial", "sans-serif"]


def _mpl_color(value: str):
    if value.startswith("rgba(") and value.endswith(")"):
        parts = [item.strip() for item in value[5:-1].split(",")]
        red, green, blue = [int(parts[index]) for index in range(3)]
        alpha = float(parts[3])
        return (red / 255, green / 255, blue / 255, alpha)
    return value


def _style_figure() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": TOKENS.paper_bg,
            "axes.facecolor": "none",
            "savefig.facecolor": TOKENS.paper_bg,
            "font.family": _font_list(TOKENS.font_family),
            "font.size": 11,
            "text.color": TOKENS.text_primary,
            "axes.labelcolor": TOKENS.text_secondary,
            "xtick.color": TOKENS.text_secondary,
            "ytick.color": TOKENS.text_primary,
        }
    )


def _ranked_hubs(hub_table: pd.DataFrame) -> pd.DataFrame:
    return hub_table.sort_values(
        ["ai_per_10000_total_jobs", "ai_job_postings"],
        ascending=[False, False],
    ).reset_index(drop=True)


def _add_card(fig: plt.Figure, box: tuple[float, float, float, float], facecolor: str) -> None:
    x0, y0, width, height = box
    patch = FancyBboxPatch(
        (x0, y0),
        width,
        height,
        boxstyle="round,pad=0.012,rounding_size=0.024",
        transform=fig.transFigure,
        linewidth=1.0,
        edgecolor=_mpl_color(TOKENS.border_color),
        facecolor=_mpl_color(facecolor),
        zorder=-10,
    )
    fig.add_artist(patch)


def _add_hub_labels(map_ax: plt.Axes, merged: gpd.GeoDataFrame) -> None:
    selected = merged.loc[merged["canton_abbr"].isin(LOCAL_HUB_LABEL_OFFSETS)].copy()
    selected["label_point"] = selected.geometry.representative_point()

    for _, row in selected.iterrows():
        point = row["label_point"]
        dx, dy = LOCAL_HUB_LABEL_OFFSETS[row["canton_abbr"]]
        align = "left" if dx >= 0 else "right"
        box_alignment = (0.0, 0.5) if dx >= 0 else (1.0, 0.5)

        map_ax.scatter(
            point.x,
            point.y,
            s=24,
            facecolor=HUB_MARKER_COLOR,
            edgecolor=TOKENS.paper_bg,
            linewidth=1.0,
            zorder=6,
        )

        name_area = TextArea(
            row["canton"],
            textprops={
                "fontsize": 10.2,
                "fontweight": "bold",
                "color": TOKENS.text_primary,
                "ha": align,
                "fontfamily": _font_list(TOKENS.title_family),
            },
        )
        score_area = TextArea(
            f'{row["ai_per_10000_total_jobs"]:.1f} / 10k jobs',
            textprops={
                "fontsize": 8.6,
                "color": TOKENS.text_secondary,
                "ha": align,
                "fontfamily": _font_list(TOKENS.font_family),
            },
        )
        label_box = VPacker(children=[name_area, score_area], align=align, pad=0, sep=1)
        annotation = AnnotationBbox(
            label_box,
            (point.x, point.y),
            xybox=(dx, dy),
            xycoords="data",
            boxcoords="offset points",
            box_alignment=box_alignment,
            frameon=True,
            pad=0.35,
            bboxprops={
                "facecolor": _mpl_color(TOKENS.callout_bg),
                "edgecolor": _mpl_color(TOKENS.border_color),
                "linewidth": 1.0,
                "boxstyle": "round,pad=0.35,rounding_size=0.18",
            },
            arrowprops={
                "arrowstyle": "-",
                "color": _mpl_color(TOKENS.text_faint),
                "linewidth": 0.9,
                "shrinkA": 7,
                "shrinkB": 5,
            },
            annotation_clip=False,
            zorder=7,
        )
        map_ax.add_artist(annotation)


def _draw_hub_label_block(ax: plt.Axes, ranked: pd.DataFrame) -> None:
    y_positions = STACKED_ROW_START + np.arange(len(ranked)) * STACKED_ROW_STEP
    for y_position, (_, row) in zip(y_positions, ranked.iterrows()):
        ax.text(
            STACKED_LABEL_X,
            y_position - 0.18,
            row["canton"],
            ha="left",
            va="center",
            fontsize=11.4,
            fontweight="bold",
            color=TOKENS.text_primary,
            fontfamily=_font_list(TOKENS.title_family),
            clip_on=False,
        )
        ax.text(
            STACKED_LABEL_X,
            y_position + 0.20,
            f'{row["ai_per_10000_total_jobs"]:.1f} / 10k jobs',
            ha="left",
            va="center",
            fontsize=8.9,
            color=TOKENS.text_secondary,
            fontfamily=_font_list(TOKENS.font_family),
            clip_on=False,
        )


def _draw_stacked_bars(ax: plt.Axes, hub_table: pd.DataFrame, title: str, subtitle: str | None) -> None:
    ranked = _ranked_hubs(hub_table)
    y_positions = STACKED_ROW_START + np.arange(len(ranked)) * STACKED_ROW_STEP
    left = np.zeros(len(ranked))

    for sector_column in STACKED_BAR_ORDER:
        share_column = sector_column.replace("_jobs", "_share")
        values = ranked[share_column].to_numpy()
        ax.barh(
            y_positions,
            values,
            left=left,
            height=0.64,
            color=SECTOR_COLORS[sector_column],
            edgecolor=_mpl_color(TOKENS.secondary_card_bg),
            linewidth=1.0,
            label=SECTOR_LABELS[sector_column],
        )
        left += values

    ax.set_xlim(-54, 100)
    ax.set_ylim(-2.20, y_positions[-1] + 0.80)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks([])
    ax.invert_yaxis()
    ax.set_xlabel("Share of selected proxy sectors (%)", labelpad=7, fontsize=10.4)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="x", length=0)

    ax.text(
        0.0,
        1.10,
        title,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=17,
        fontweight="bold",
        color=TOKENS.text_primary,
        fontfamily=_font_list(TOKENS.title_family),
    )
    if subtitle:
        ax.text(
            0.0,
            1.03,
            subtitle,
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=9.6,
            color=TOKENS.text_secondary,
            fontfamily=_font_list(TOKENS.font_family),
        )

    legend = ax.legend(
        ncols=3,
        frameon=False,
        loc="upper left",
        bbox_to_anchor=(0.0, 1.03),
        fontsize=9.4,
        columnspacing=1.6,
        handlelength=1.7,
        handletextpad=0.5,
        borderaxespad=0.0,
    )
    for text in legend.get_texts():
        text.set_color(TOKENS.text_secondary)

    _draw_hub_label_block(ax, ranked)


def _add_robot_block(fig: plt.Figure) -> None:
    bubble_text = (
        "Zurich remains among the main hubs,\n"
        "but canton size changes the ranking."
    )
    overlay_ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=24)
    overlay_ax.set_axis_off()
    bubble_x, bubble_y = 0.625, 0.803
    bubble_w, bubble_h = 0.215, 0.072
    bubble_patch = FancyBboxPatch(
        (bubble_x, bubble_y),
        bubble_w,
        bubble_h,
        boxstyle="round,pad=0.010,rounding_size=0.018",
        facecolor=_mpl_color(TOKENS.callout_bg),
        edgecolor=_mpl_color(TOKENS.border_color),
        linewidth=1.0,
        transform=overlay_ax.transAxes,
    )
    overlay_ax.add_patch(bubble_patch)
    tail_patch = plt.Polygon(
        [
            (bubble_x + bubble_w - 0.004, bubble_y + 0.026),
            (bubble_x + bubble_w + 0.014, bubble_y + 0.020),
            (0.900, 0.790),
        ],
        closed=True,
        facecolor=_mpl_color(TOKENS.callout_bg),
        edgecolor=_mpl_color(TOKENS.border_color),
        linewidth=1.0,
        transform=overlay_ax.transAxes,
        joinstyle="round",
    )
    overlay_ax.add_patch(tail_patch)
    if ROBOT_PATH.exists():
        robot_ax = fig.add_axes([0.888, 0.736, 0.053, 0.112], zorder=25)
        robot_ax.imshow(mpimg.imread(ROBOT_PATH))
        robot_ax.set_axis_off()
    overlay_ax.text(
        bubble_x + bubble_w / 2,
        bubble_y + bubble_h / 2,
        bubble_text,
        ha="center",
        va="center",
        fontsize=8.75,
        color=TOKENS.text_primary,
        fontfamily=_font_list(TOKENS.font_family),
        transform=overlay_ax.transAxes,
    )


def build_main_figure(canton_shapes: gpd.GeoDataFrame, canton_table: pd.DataFrame) -> gpd.GeoDataFrame:
    return canton_shapes.merge(
        canton_table,
        on=["canton_abbr", "canton"],
        how="left",
        validate="one_to_one",
    )


def export_figures(
    canton_shapes: gpd.GeoDataFrame,
    canton_table: pd.DataFrame,
    hub_table: pd.DataFrame,
) -> list[str]:
    _style_figure()
    merged = build_main_figure(canton_shapes, canton_table)
    colormap = LinearSegmentedColormap.from_list("enzo_swiss_ai_map", MAP_CMAP_COLORS)

    fig = plt.figure(figsize=(TOKENS.export_width / 150, TOKENS.export_height / 150))
    fig.patch.set_facecolor(TOKENS.paper_bg)

    main_card_box = (0.03, 0.11, 0.58, 0.77)
    side_card_box = (0.645, 0.115, 0.338, 0.605)
    _add_card(fig, main_card_box, TOKENS.main_card_bg)
    _add_card(fig, side_card_box, TOKENS.secondary_card_bg)

    map_ax = fig.add_axes([0.06, 0.21, 0.52, 0.53])
    bars_ax = fig.add_axes([0.665, 0.218, 0.304, 0.404])
    colorbar_axis = fig.add_axes([0.19, 0.155, 0.26, 0.018])

    choropleth = merged.plot(
        column="ai_per_10000_total_jobs",
        ax=map_ax,
        cmap=colormap,
        linewidth=0.9,
        edgecolor=_mpl_color(TOKENS.border_color),
    )
    merged.boundary.plot(ax=map_ax, color=_mpl_color(TOKENS.border_color), linewidth=0.7)
    _add_hub_labels(map_ax, merged)
    map_ax.set_axis_off()

    fig.text(
        0.055,
        0.84,
        "Swiss AI hiring intensity, by canton",
        ha="left",
        va="top",
        fontsize=22,
        fontweight="bold",
        color=TOKENS.text_primary,
        fontfamily=_font_list(TOKENS.title_family),
    )
    fig.text(
        0.055,
        0.804,
        "AI job postings per 10,000 canton jobs",
        ha="left",
        va="top",
        fontsize=12,
        color=TOKENS.text_secondary,
        fontfamily=_font_list(TOKENS.font_family),
    )

    colorbar = fig.colorbar(
        choropleth.collections[0],
        cax=colorbar_axis,
        orientation="horizontal",
    )
    colorbar.outline.set_visible(False)
    colorbar.ax.tick_params(labelsize=9, length=0, colors=TOKENS.text_secondary)
    colorbar.ax.xaxis.label.set_color(TOKENS.text_secondary)
    colorbar.set_label("AI job postings per 10,000 jobs", fontsize=9, labelpad=2)
    colorbar_axis.set_facecolor("none")

    _draw_stacked_bars(
        bars_ax,
        hub_table,
        title="Hub sector mix",
        subtitle="Selected hubs: biggest proxy sectors and their shares",
    )
    _add_robot_block(fig)

    bars_ax.text(
        0.0,
        -0.16,
        "Stacked shares reflect only the five proxy sectors.",
        transform=bars_ax.transAxes,
        ha="left",
        va="top",
        fontsize=9,
        color=TOKENS.text_secondary,
        fontfamily=_font_list(TOKENS.font_family),
    )

    fig.text(
        0.055,
        0.058,
        "04/2026",
        fontsize=9.3,
        color=TOKENS.text_secondary,
        ha="left",
        fontfamily=_font_list(TOKENS.font_family),
    )
    fig.text(
        0.055,
        0.034,
        "Sources: HSLU AI Jobs Report 2025, OFS STATENT 2023, provided canton geojson.",
        fontsize=9.1,
        color=TOKENS.text_secondary,
        ha="left",
        fontfamily=_font_list(TOKENS.font_family),
    )
    fig.text(
        0.965,
        0.034,
        "Made by Enzo Charolois",
        fontsize=9.1,
        color=TOKENS.text_secondary,
        ha="right",
        fontfamily=_font_list(TOKENS.font_family),
    )

    fig.savefig(MAIN_FIGURE_PATH, dpi=300, bbox_inches="tight")
    plt.close(fig)

    hub_fig = plt.figure(figsize=(10.6, 6.8))
    hub_fig.patch.set_facecolor(TOKENS.paper_bg)
    hub_card_box = (0.03, 0.11, 0.94, 0.78)
    _add_card(hub_fig, hub_card_box, TOKENS.secondary_card_bg)
    hub_ax = hub_fig.add_axes([0.10, 0.20, 0.82, 0.56])
    _draw_stacked_bars(
        hub_ax,
        hub_table,
        title="Proxy-sector composition of selected Swiss AI hubs",
        subtitle="Categorical sector shares; global score shown under each hub",
    )
    hub_ax.text(
        0.0,
        -0.18,
        "Shares are computed only inside the five proxy sectors.",
        transform=hub_ax.transAxes,
        ha="left",
        va="top",
        fontsize=9,
        color=TOKENS.text_secondary,
        fontfamily=_font_list(TOKENS.font_family),
    )
    hub_fig.savefig(HUB_FIGURE_PATH, dpi=300, bbox_inches="tight")
    plt.close(hub_fig)

    return [str(MAIN_FIGURE_PATH), str(HUB_FIGURE_PATH)]
