from __future__ import annotations

import base64
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from features import AnalysisBundle
from model import RegressionSummary


PAPER_BG = "#101a29"
PLOT_BG = "#152131"
MAIN_CARD_BG = "rgba(22, 33, 49, 0.96)"
SECONDARY_CARD_BG = "rgba(20, 31, 46, 0.93)"
CALLOUT_BG = "rgba(18, 28, 43, 0.90)"
BORDER_COLOR = "rgba(214, 224, 239, 0.12)"
BORDER_STRONG = "rgba(214, 224, 239, 0.20)"
GRID_COLOR = "rgba(214, 224, 239, 0.08)"
TEXT_PRIMARY = "#EAF0F7"
TEXT_SECONDARY = "#A5B4C8"
TEXT_FAINT = "rgba(165, 180, 200, 0.74)"
JOB_TRACKER_COLOR = "#7F9EE8"
SHIFTED_WEA_COLOR = "#C9B07F"
UNSHIFTED_WEA_COLOR = "rgba(148, 165, 186, 0.24)"
FORECAST_LINE = "rgba(127, 158, 232, 0.78)"
FORECAST_FILL = "rgba(127, 158, 232, 0.12)"
LAG_LINE = "rgba(165, 180, 200, 0.48)"
LAG_BAND = "rgba(201, 176, 127, 0.08)"
HIGHLIGHT_COLOR = "#E6C88E"
FONT_FAMILY = "Aptos, Segoe UI, Arial, sans-serif"
TITLE_FAMILY = "Aptos Display, Avenir Next, Segoe UI, Arial, sans-serif"
EXPORT_WIDTH = 1800
EXPORT_HEIGHT = 1220

COPY = {
    "en": {
        "title": "Weekly economic activity appears to lead Swiss hiring demand by about {best_lag} weeks",
        "subtitle": "Best lag overlay of SECO WEA and the KOF Swiss Job Tracker, weekly common sample",
        "callout": (
            "Economic activity tends to move first.<br>"
            "Hiring demand often follows about {best_lag} weeks later."
        ),
        "badge": "Best lag: {best_lag} weeks<br>Peak corr: {best_corr:+.2f}",
        "axis_title": "Standardized weekly move",
        "observed": "Observed",
        "wea_input": "Observed WEA input at t-5",
        "predicted": "Predicted Job Tracker YoY",
        "lag_title": "Lag correlation",
        "best_range": "Best range: {start} to {end} weeks",
        "zoom_title": "Final weeks zoom and 1 to 5 week nowcast",
        "zoom_note": (
            "Nowcast uses already observed WEA values because WEA leads hiring demand "
            "by about {best_lag} weeks."
        ),
        "nowcast_label": "Illustrative 1 to {horizon} week nowcast",
        "sources": "Sources: SECO WEA, KOF Swiss Job Tracker",
        "signature": "Made by Enzo Charolois",
    },
    "fr": {
        "title": (
            "L'activité économique hebdomadaire semble précéder la demande d'emploi "
            "en Suisse d'environ {best_lag} semaines"
        ),
        "subtitle": (
            "Superposition au meilleur décalage entre le WEA du SECO et le Swiss Job "
            "Tracker du KOF, échantillon hebdomadaire commun"
        ),
        "callout": (
            "L'activité économique a tendance à bouger en premier.<br>"
            "La demande d'emploi suit souvent environ {best_lag} semaines plus tard."
        ),
        "badge": "Meilleur décalage : {best_lag} semaines<br>Corr. max : {best_corr:+.2f}",
        "axis_title": "Mouvement hebdomadaire standardisé",
        "observed": "Observé",
        "wea_input": "Entrée WEA observée à t-5",
        "predicted": "Job Tracker YoY prédit",
        "lag_title": "Corrélation selon le décalage",
        "best_range": "Plage optimale : {start} à {end} semaines",
        "zoom_title": "Zoom sur les dernières semaines et nowcast à 1 à 5 semaines",
        "zoom_note": (
            "Le nowcast utilise des valeurs de WEA déjà observées, car le WEA précède "
            "la demande d'emploi d'environ {best_lag} semaines."
        ),
        "nowcast_label": "Nowcast illustratif à 1 à {horizon} semaines",
        "sources": "Sources : WEA du SECO, Swiss Job Tracker du KOF",
        "signature": "Réalisé par Enzo Charolois",
    },
}


def _copy(language: str, key: str, **kwargs: object) -> str:
    if language not in COPY:
        raise ValueError(f"Unsupported language '{language}'.")
    return COPY[language][key].format(**kwargs)


def _standardize(series: pd.Series) -> pd.Series:
    std = series.std(ddof=0)
    if std is None or np.isnan(std) or np.isclose(std, 0.0):
        return series * 0.0
    return (series - series.mean()) / std


def _build_overlay_frame(analysis: AnalysisBundle) -> pd.DataFrame:
    overlay = analysis.model_sample.copy()
    overlay["job_tracker_display"] = _standardize(overlay["job_tracker_yoy"])
    overlay["wea_shifted_display"] = _standardize(overlay["wea_lagged"])
    overlay["wea_unshifted_display"] = _standardize(overlay["wea"])
    return overlay


def _build_nowcast_frame(analysis: AnalysisBundle, regression: RegressionSummary) -> pd.DataFrame:
    nowcast = analysis.nowcast_inputs.copy()
    if nowcast.empty:
        return nowcast

    level_mean = analysis.model_sample["job_tracker_yoy"].mean()
    level_std = analysis.model_sample["job_tracker_yoy"].std(ddof=0)
    if np.isnan(level_std) or np.isclose(level_std, 0.0):
        level_std = 1.0
    wea_mean = analysis.model_sample["wea_lagged"].mean()
    wea_std = analysis.model_sample["wea_lagged"].std(ddof=0)
    if np.isnan(wea_std) or np.isclose(wea_std, 0.0):
        wea_std = 1.0

    nowcast["prediction"] = regression.intercept + regression.slope * nowcast["wea_lagged"]
    nowcast["lower"] = nowcast["prediction"] - regression.residual_std
    nowcast["upper"] = nowcast["prediction"] + regression.residual_std
    nowcast["prediction_display"] = (nowcast["prediction"] - level_mean) / level_std
    nowcast["lower_display"] = (nowcast["lower"] - level_mean) / level_std
    nowcast["upper_display"] = (nowcast["upper"] - level_mean) / level_std
    nowcast["wea_lagged_display"] = (nowcast["wea_lagged"] - wea_mean) / wea_std
    return nowcast


def _encode_local_image(path: Path | None) -> str | None:
    if path is None or not path.exists():
        return None
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _to_paper_x(date_value: pd.Timestamp, axis_start: pd.Timestamp, axis_end: pd.Timestamp) -> float:
    start_value = pd.Timestamp(axis_start).value
    end_value = pd.Timestamp(axis_end).value
    target_value = pd.Timestamp(date_value).value
    if end_value <= start_value:
        return 0.0
    return float((target_value - start_value) / (end_value - start_value))


def _to_paper_y(value: float, axis_min: float, axis_max: float, domain_min: float, domain_max: float) -> float:
    if axis_max <= axis_min:
        return domain_min
    normalized = (value - axis_min) / (axis_max - axis_min)
    return float(domain_min + normalized * (domain_max - domain_min))


def _add_custom_legend(figure: go.Figure, best_lag: int) -> None:
    legend_y = 1.01
    entries = [
        {
            "x0": 0.00,
            "x1": 0.04,
            "label_x": 0.045,
            "text": "Job Tracker YoY(t)",
            "color": JOB_TRACKER_COLOR,
            "width": 4.0,
            "dash": None,
        },
        {
            "x0": 0.23,
            "x1": 0.27,
            "label_x": 0.275,
            "text": f"WEA(t-{best_lag})",
            "color": SHIFTED_WEA_COLOR,
            "width": 3.0,
            "dash": None,
        },
        {
            "x0": 0.39,
            "x1": 0.43,
            "label_x": 0.435,
            "text": "WEA(t)",
            "color": UNSHIFTED_WEA_COLOR,
            "width": 2.0,
            "dash": "dot",
        },
    ]

    for entry in entries:
        figure.add_shape(
            type="line",
            xref="paper",
            yref="paper",
            x0=entry["x0"],
            x1=entry["x1"],
            y0=legend_y,
            y1=legend_y,
            line=dict(color=entry["color"], width=entry["width"], dash=entry["dash"]),
        )
        figure.add_annotation(
            x=entry["label_x"],
            y=legend_y,
            xref="paper",
            yref="paper",
            text=entry["text"],
            showarrow=False,
            xanchor="left",
            yanchor="middle",
            font=dict(color=TEXT_SECONDARY, size=12, family=FONT_FAMILY),
        )


def _add_story_elements(
    figure: go.Figure,
    best_lag: int,
    best_corr: float,
    robot_path: Path | None,
    language: str,
) -> None:
    figure.add_annotation(
        x=0.71,
        y=0.92,
        xref="paper",
        yref="paper",
        text=_copy(language, "callout", best_lag=best_lag),
        showarrow=False,
        xanchor="left",
        align="left",
        font=dict(color=TEXT_PRIMARY, size=14, family=FONT_FAMILY),
        bgcolor=CALLOUT_BG,
        bordercolor=BORDER_COLOR,
        borderwidth=1,
        borderpad=11,
    )
    figure.add_annotation(
        x=0.075,
        y=0.40,
        xref="paper",
        yref="paper",
        text=_copy(language, "badge", best_lag=best_lag, best_corr=best_corr),
        showarrow=False,
        xanchor="left",
        align="left",
        font=dict(color=TEXT_PRIMARY, size=12, family=FONT_FAMILY),
        bgcolor=CALLOUT_BG,
        bordercolor=BORDER_COLOR,
        borderwidth=1,
        borderpad=9,
    )

    robot_source = _encode_local_image(robot_path)
    if robot_source is not None:
        figure.add_layout_image(
            dict(
                source=robot_source,
                xref="paper",
                yref="paper",
                x=0.978,
                y=0.825,
                sizex=0.064,
                sizey=0.118,
                xanchor="right",
                yanchor="middle",
                sizing="contain",
                opacity=0.98,
                layer="above",
            )
        )


def build_premium_figure(
    analysis: AnalysisBundle,
    regression: RegressionSummary,
    robot_path: Path | None = None,
    language: str = "en",
) -> go.Figure:
    overlay = _build_overlay_frame(analysis)
    nowcast = _build_nowcast_frame(analysis, regression)
    lag_corr = analysis.lag_correlations.copy()
    best_row = lag_corr.loc[lag_corr["lag"] == analysis.best_lag].iloc[0]
    best_corr = float(best_row["correlation"])
    best_range_start = max(int(lag_corr["lag"].min()), analysis.best_lag - 1)
    best_range_end = min(int(lag_corr["lag"].max()), analysis.best_lag + 1)
    last_observed_date = overlay["date"].iloc[-1]

    figure = go.Figure()

    x_main_domain = [0.0, 1.0]
    y_main_domain = [0.36, 0.98]
    x_lag_domain = [0.05, 0.31]
    y_bottom_domain = [0.08, 0.26]
    x_focus_domain = [0.42, 0.97]

    for series_name, color, width, dash in [
        ("wea_unshifted_display", UNSHIFTED_WEA_COLOR, 1.5, "dot"),
        ("wea_shifted_display", SHIFTED_WEA_COLOR, 3.0, None),
        ("job_tracker_display", JOB_TRACKER_COLOR, 4.4, None),
    ]:
        figure.add_trace(
            go.Scatter(
                x=overlay["date"],
                y=overlay[series_name],
                mode="lines",
                showlegend=False,
                line=dict(color=color, width=width, dash=dash),
                xaxis="x",
                yaxis="y",
            )
        )

    if not nowcast.empty:
        main_band_x = pd.concat([overlay["date"].tail(1), nowcast["date"]])
        main_band_half_width = float(nowcast["upper_display"].iloc[0] - nowcast["prediction_display"].iloc[0])
        main_anchor_center = float(overlay["job_tracker_display"].iloc[-1])
        main_band_upper = pd.concat(
            [pd.Series([main_anchor_center + main_band_half_width]), nowcast["upper_display"]],
            ignore_index=True,
        )
        main_band_lower = pd.concat(
            [pd.Series([main_anchor_center - main_band_half_width]), nowcast["lower_display"]],
            ignore_index=True,
        )
        figure.add_trace(
            go.Scatter(
                x=pd.concat([main_band_x, main_band_x[::-1]]),
                y=pd.concat([main_band_upper, main_band_lower[::-1]]),
                mode="lines",
                fill="toself",
                fillcolor=FORECAST_FILL,
                line=dict(color="rgba(0,0,0,0)"),
                hoverinfo="skip",
                showlegend=False,
                xaxis="x",
                yaxis="y",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=pd.concat([overlay["date"].tail(1), nowcast["date"]]),
                y=pd.concat([overlay["job_tracker_display"].tail(1), nowcast["prediction_display"]]),
                mode="lines",
                showlegend=False,
                line=dict(color=FORECAST_LINE, width=2.8, dash="dash"),
                xaxis="x",
                yaxis="y",
            )
        )

    figure.add_trace(
        go.Scatter(
            x=lag_corr["lag"],
            y=lag_corr["correlation"],
            mode="lines+markers",
            line=dict(color=LAG_LINE, width=1.9),
            marker=dict(size=5, color=LAG_LINE),
            showlegend=False,
            xaxis="x2",
            yaxis="y2",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[analysis.best_lag],
            y=[best_corr],
            mode="markers",
            marker=dict(size=10, color=HIGHLIGHT_COLOR, line=dict(color=PLOT_BG, width=1.4)),
            showlegend=False,
            xaxis="x2",
            yaxis="y2",
        )
    )

    focus_end = nowcast["date"].iloc[-1] if not nowcast.empty else overlay["date"].iloc[-1]
    focus_start_date = pd.Timestamp(year=focus_end.year, month=5, day=1)
    if focus_start_date >= focus_end:
        focus_start_date = max(overlay["date"].min(), focus_end - pd.Timedelta(weeks=8))
    focus_observed = overlay.loc[overlay["date"] >= focus_start_date].copy()

    for series_name, color, width, dash in [
        ("wea_unshifted_display", UNSHIFTED_WEA_COLOR, 1.4, "dot"),
        ("wea_shifted_display", SHIFTED_WEA_COLOR, 2.7, None),
        ("job_tracker_display", JOB_TRACKER_COLOR, 3.7, None),
    ]:
        figure.add_trace(
            go.Scatter(
                x=focus_observed["date"],
                y=focus_observed[series_name],
                mode="lines",
                showlegend=False,
                line=dict(color=color, width=width, dash=dash),
                xaxis="x3",
                yaxis="y3",
            )
        )

    if not nowcast.empty:
        focus_band_x = pd.concat([focus_observed["date"].tail(1), nowcast["date"]])
        focus_band_half_width = float(nowcast["upper_display"].iloc[0] - nowcast["prediction_display"].iloc[0])
        focus_anchor_center = float(focus_observed["job_tracker_display"].iloc[-1])
        focus_band_upper = pd.concat(
            [pd.Series([focus_anchor_center + focus_band_half_width]), nowcast["upper_display"]],
            ignore_index=True,
        )
        focus_band_lower = pd.concat(
            [pd.Series([focus_anchor_center - focus_band_half_width]), nowcast["lower_display"]],
            ignore_index=True,
        )
        figure.add_trace(
            go.Scatter(
                x=pd.concat([focus_observed["date"].tail(1), nowcast["date"]]),
                y=pd.concat([focus_observed["wea_shifted_display"].tail(1), nowcast["wea_lagged_display"]]),
                mode="lines",
                showlegend=False,
                line=dict(color=SHIFTED_WEA_COLOR, width=2.9, dash="dash"),
                xaxis="x3",
                yaxis="y3",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=nowcast["date"],
                y=nowcast["wea_lagged_display"],
                mode="markers",
                showlegend=False,
                marker=dict(
                    size=5,
                    color=SHIFTED_WEA_COLOR,
                    symbol="circle-open",
                    line=dict(color=SHIFTED_WEA_COLOR, width=1.2),
                ),
                xaxis="x3",
                yaxis="y3",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=pd.concat([focus_band_x, focus_band_x[::-1]]),
                y=pd.concat([focus_band_upper, focus_band_lower[::-1]]),
                mode="lines",
                fill="toself",
                fillcolor=FORECAST_FILL,
                line=dict(color="rgba(0,0,0,0)"),
                hoverinfo="skip",
                showlegend=False,
                xaxis="x3",
                yaxis="y3",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=pd.concat([focus_observed["date"].tail(1), nowcast["date"]]),
                y=pd.concat([focus_observed["job_tracker_display"].tail(1), nowcast["prediction_display"]]),
                mode="lines",
                showlegend=False,
                line=dict(color=FORECAST_LINE, width=2.8, dash="dash"),
                xaxis="x3",
                yaxis="y3",
            )
        )

    figure.update_layout(
        width=EXPORT_WIDTH,
        height=EXPORT_HEIGHT,
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(color=TEXT_PRIMARY, family=FONT_FAMILY, size=14),
        margin=dict(t=175, r=70, b=72, l=82),
        title=dict(
            text=_copy(language, "title", best_lag=analysis.best_lag),
            x=0.0,
            xanchor="left",
            y=0.985,
            yanchor="top",
            font=dict(color=TEXT_PRIMARY, size=31, family=TITLE_FAMILY),
        ),
        xaxis=dict(
            domain=x_main_domain,
            anchor="y",
            showgrid=True,
            gridcolor=GRID_COLOR,
            showline=False,
            zeroline=False,
            tickfont=dict(color=TEXT_SECONDARY, size=11),
            tickformat="%Y",
        ),
        yaxis=dict(
            domain=y_main_domain,
            anchor="x",
            showgrid=True,
            gridcolor=GRID_COLOR,
            showline=False,
            zeroline=True,
            zerolinecolor="rgba(214, 224, 239, 0.10)",
            tickfont=dict(color=TEXT_SECONDARY, size=11),
            title=dict(text=_copy(language, "axis_title"), font=dict(color=TEXT_SECONDARY, size=12)),
        ),
        xaxis2=dict(
            domain=x_lag_domain,
            anchor="y2",
            showgrid=False,
            showline=False,
            zeroline=False,
            tickfont=dict(color=TEXT_FAINT, size=9),
            dtick=2,
        ),
        yaxis2=dict(
            domain=y_bottom_domain,
            anchor="x2",
            showgrid=True,
            gridcolor="rgba(214, 224, 239, 0.05)",
            showline=False,
            zeroline=False,
            tickfont=dict(color=TEXT_FAINT, size=9),
        ),
        xaxis3=dict(
            domain=x_focus_domain,
            anchor="y3",
            showgrid=True,
            gridcolor="rgba(214, 224, 239, 0.06)",
            showline=False,
            zeroline=False,
            tickfont=dict(color=TEXT_SECONDARY, size=10),
            tickformat="%b %d",
        ),
        yaxis3=dict(
            domain=y_bottom_domain,
            anchor="x3",
            showgrid=True,
            gridcolor="rgba(214, 224, 239, 0.05)",
            showline=False,
            zeroline=True,
            zerolinecolor="rgba(214, 224, 239, 0.08)",
            tickfont=dict(color=TEXT_SECONDARY, size=10),
        ),
        shapes=[
            dict(
                type="rect",
                xref="paper",
                yref="paper",
                x0=0.035,
                x1=0.335,
                y0=0.06,
                y1=0.29,
                fillcolor=SECONDARY_CARD_BG,
                line=dict(color=BORDER_COLOR, width=1),
                layer="below",
            ),
            dict(
                type="rect",
                xref="paper",
                yref="paper",
                x0=0.40,
                x1=0.985,
                y0=0.05,
                y1=0.295,
                fillcolor=SECONDARY_CARD_BG,
                line=dict(color=BORDER_COLOR, width=1),
                layer="below",
            ),
            dict(
                type="rect",
                xref="x2",
                yref="paper",
                x0=best_range_start,
                x1=best_range_end,
                y0=y_bottom_domain[0],
                y1=y_bottom_domain[1],
                fillcolor=LAG_BAND,
                line=dict(width=0),
                layer="below",
            ),
        ],
    )

    if not nowcast.empty:
        figure.add_shape(
            type="rect",
            xref="x",
            yref="paper",
            x0=overlay["date"].iloc[-1],
            x1=nowcast["date"].iloc[-1],
            y0=y_main_domain[0],
            y1=y_main_domain[1],
            fillcolor="rgba(127, 158, 232, 0.04)",
            line=dict(width=0),
            layer="below",
        )
        figure.add_shape(
            type="rect",
            xref="x3",
            yref="paper",
            x0=overlay["date"].iloc[-1],
            x1=nowcast["date"].iloc[-1],
            y0=y_bottom_domain[0],
            y1=y_bottom_domain[1],
            fillcolor="rgba(127, 158, 232, 0.05)",
            line=dict(width=0),
            layer="below",
        )

    x_main_min = overlay["date"].iloc[0]
    x_main_max = nowcast["date"].iloc[-1] if not nowcast.empty else overlay["date"].iloc[-1]
    y_main_series = [
        overlay["job_tracker_display"],
        overlay["wea_shifted_display"],
        overlay["wea_unshifted_display"],
    ]
    if not nowcast.empty:
        y_main_series.extend([nowcast["lower_display"], nowcast["upper_display"]])
    y_main = pd.concat(y_main_series, ignore_index=True).dropna()
    y_main_pad = max(0.35, (y_main.max() - y_main.min()) * 0.18)
    main_y_min = float(y_main.min() - y_main_pad)
    main_y_max = float(y_main.max() + y_main_pad)
    main_x_end = x_main_max + pd.Timedelta(weeks=1)
    figure.layout.xaxis.range = [x_main_min, main_x_end]
    figure.layout.yaxis.range = [main_y_min, main_y_max]

    corr_min = float(lag_corr["correlation"].min())
    corr_max = float(lag_corr["correlation"].max())
    corr_pad = max(0.012, (corr_max - corr_min) * 0.24)
    figure.layout.yaxis2.range = [corr_min - corr_pad, corr_max + corr_pad]

    focus_end = nowcast["date"].iloc[-1] if not nowcast.empty else focus_observed["date"].iloc[-1]
    focus_y_series = [
        focus_observed["job_tracker_display"],
        focus_observed["wea_shifted_display"],
        focus_observed["wea_unshifted_display"],
    ]
    if not nowcast.empty:
        focus_y_series.extend([nowcast["lower_display"], nowcast["upper_display"]])
    focus_y = pd.concat(focus_y_series, ignore_index=True).dropna()
    focus_pad = max(0.18, (focus_y.max() - focus_y.min()) * 0.18)
    figure.layout.xaxis3.range = [focus_start_date, focus_end + pd.Timedelta(days=4)]
    figure.layout.yaxis3.range = [focus_y.min() - focus_pad, focus_y.max() + focus_pad]

    zoom_rect_y0 = max(-2.0, main_y_min + 0.05)
    zoom_rect_y1 = min(1.0, main_y_max - 0.10)
    main_box_x0 = _to_paper_x(focus_start_date, x_main_min, main_x_end)
    main_box_x1 = _to_paper_x(focus_end, x_main_min, main_x_end)
    box_y0 = _to_paper_y(zoom_rect_y0, main_y_min, main_y_max, y_main_domain[0], y_main_domain[1])
    box_y1 = _to_paper_y(zoom_rect_y1, main_y_min, main_y_max, y_main_domain[0], y_main_domain[1])
    zoom_top_y = 0.295
    zoom_left_x = 0.43
    zoom_right_x = 0.955

    figure.add_shape(
        type="rect",
        xref="x",
        yref="y",
        x0=focus_start_date,
        x1=focus_end,
        y0=zoom_rect_y0,
        y1=zoom_rect_y1,
        line=dict(color="rgba(230, 200, 142, 0.45)", width=1.2),
        fillcolor="rgba(230, 200, 142, 0.03)",
        layer="above",
    )
    figure.add_shape(
        type="line",
        xref="paper",
        yref="paper",
        x0=main_box_x0,
        y0=box_y0,
        x1=zoom_left_x,
        y1=zoom_top_y,
        line=dict(color="rgba(165, 180, 200, 0.26)", width=1),
        layer="above",
    )
    figure.add_shape(
        type="line",
        xref="paper",
        yref="paper",
        x0=main_box_x1,
        y0=box_y0,
        x1=zoom_right_x,
        y1=zoom_top_y,
        line=dict(color="rgba(165, 180, 200, 0.26)", width=1),
        layer="above",
    )

    if not nowcast.empty:
        figure.add_shape(
            type="line",
            xref="x3",
            yref="paper",
            x0=last_observed_date,
            x1=last_observed_date,
            y0=y_bottom_domain[0],
            y1=y_bottom_domain[1],
            line=dict(color="rgba(214, 224, 239, 0.22)", width=1, dash="dash"),
            layer="above",
        )
        observed_mid = focus_start_date + (last_observed_date - focus_start_date) / 2
        nowcast_mid = last_observed_date + (focus_end - last_observed_date) / 2
        figure.add_annotation(
            x=observed_mid,
            y=y_bottom_domain[1] - 0.012,
            xref="x3",
            yref="paper",
            text=_copy(language, "observed"),
            showarrow=False,
            font=dict(color=TEXT_FAINT, size=10, family=FONT_FAMILY),
        )
        wea_label_index = 1 if len(nowcast) > 1 else 0
        figure.add_annotation(
            x=nowcast["date"].iloc[wea_label_index],
            y=float(nowcast["wea_lagged_display"].iloc[wea_label_index]),
            xref="x3",
            yref="y3",
            text=_copy(language, "wea_input"),
            showarrow=True,
            xanchor="left",
            ax=42,
            ay=-18,
            arrowhead=0,
            arrowwidth=1,
            arrowcolor="rgba(201, 176, 127, 0.55)",
            font=dict(color=SHIFTED_WEA_COLOR, size=10, family=FONT_FAMILY),
            bgcolor="rgba(16, 26, 41, 0.68)",
            bordercolor="rgba(201, 176, 127, 0.22)",
            borderwidth=1,
            borderpad=4,
        )
        prediction_label_index = 2 if len(nowcast) > 2 else len(nowcast) - 1
        figure.add_annotation(
            x=nowcast["date"].iloc[prediction_label_index],
            y=float(nowcast["prediction_display"].iloc[prediction_label_index]),
            xref="x3",
            yref="y3",
            text=_copy(language, "predicted"),
            showarrow=True,
            xanchor="left",
            ax=44,
            ay=22,
            arrowhead=0,
            arrowwidth=1,
            arrowcolor="rgba(127, 158, 232, 0.55)",
            font=dict(color=JOB_TRACKER_COLOR, size=10, family=FONT_FAMILY),
            bgcolor="rgba(16, 26, 41, 0.68)",
            bordercolor="rgba(127, 158, 232, 0.22)",
            borderwidth=1,
            borderpad=4,
        )

    figure.add_annotation(
        x=0.0,
        y=1.065,
        xref="paper",
        yref="paper",
        text=_copy(language, "subtitle"),
        showarrow=False,
        xanchor="left",
        font=dict(color=TEXT_SECONDARY, size=15, family=FONT_FAMILY),
    )
    _add_custom_legend(figure, analysis.best_lag)
    _add_story_elements(figure, analysis.best_lag, best_corr, robot_path, language)

    figure.add_annotation(
        x=0.07,
        y=0.27,
        xref="paper",
        yref="paper",
        text=_copy(language, "lag_title"),
        showarrow=False,
        xanchor="left",
        font=dict(color=TEXT_PRIMARY, size=11, family=FONT_FAMILY),
    )
    figure.add_annotation(
        x=0.07,
        y=0.08,
        xref="paper",
        yref="paper",
        text=_copy(language, "best_range", start=best_range_start, end=best_range_end),
        showarrow=False,
        xanchor="left",
        font=dict(color=TEXT_FAINT, size=10, family=FONT_FAMILY),
    )
    figure.add_annotation(
        x=0.43,
        y=0.27,
        xref="paper",
        yref="paper",
        text=_copy(language, "zoom_title"),
        showarrow=False,
        xanchor="left",
        font=dict(color=TEXT_PRIMARY, size=11, family=FONT_FAMILY),
    )
    figure.add_annotation(
        x=0.43,
        y=0.08,
        xref="paper",
        yref="paper",
        text=_copy(language, "zoom_note", best_lag=analysis.best_lag),
        showarrow=False,
        xanchor="left",
        font=dict(color=TEXT_FAINT, size=10, family=FONT_FAMILY),
    )
    figure.add_annotation(
        x=nowcast_mid if not nowcast.empty else focus_end,
        y=float(focus_y.max() + focus_pad * 0.20),
        xref="x3",
        yref="y3",
        text=_copy(language, "nowcast_label", horizon=int(nowcast["horizon"].iloc[-1])) if not nowcast.empty else "",
        showarrow=False,
        xanchor="center",
        font=dict(color=TEXT_SECONDARY, size=11, family=FONT_FAMILY),
        bgcolor="rgba(16, 26, 41, 0.72)" if not nowcast.empty else "rgba(0,0,0,0)",
        bordercolor=BORDER_COLOR if not nowcast.empty else "rgba(0,0,0,0)",
        borderwidth=1 if not nowcast.empty else 0,
        borderpad=6,
    )
    figure.add_annotation(
        x=analysis.best_lag,
        y=best_corr,
        xref="x2",
        yref="y2",
        text=f"{analysis.best_lag}w",
        showarrow=False,
        yshift=13,
        font=dict(color=HIGHLIGHT_COLOR, size=10, family=FONT_FAMILY),
    )
    figure.add_annotation(
        x=0.0,
        y=-0.045,
        xref="paper",
        yref="paper",
        text=_copy(language, "sources"),
        showarrow=False,
        xanchor="left",
        font=dict(color=TEXT_SECONDARY, size=12, family=FONT_FAMILY),
    )
    figure.add_annotation(
        x=1.0,
        y=-0.045,
        xref="paper",
        yref="paper",
        text=_copy(language, "signature"),
        showarrow=False,
        xanchor="right",
        font=dict(color=TEXT_SECONDARY, size=12, family=FONT_FAMILY),
    )

    return figure
def export_figures(figures: dict[str, go.Figure], output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    for path in output_dir.iterdir():
        if path.is_file():
            path.unlink()

    output_paths = {
        "en_png": output_dir / "final_figure_en.png",
        "en_svg": output_dir / "final_figure_en.svg",
        "fr_png": output_dir / "figure_finale_fr.png",
        "fr_svg": output_dir / "figure_finale_fr.svg",
    }

    figures["en"].write_image(str(output_paths["en_png"]), width=EXPORT_WIDTH, height=EXPORT_HEIGHT, scale=2)
    figures["en"].write_image(str(output_paths["en_svg"]), width=EXPORT_WIDTH, height=EXPORT_HEIGHT)
    figures["fr"].write_image(str(output_paths["fr_png"]), width=EXPORT_WIDTH, height=EXPORT_HEIGHT, scale=2)
    figures["fr"].write_image(str(output_paths["fr_svg"]), width=EXPORT_WIDTH, height=EXPORT_HEIGHT)

    return output_paths
