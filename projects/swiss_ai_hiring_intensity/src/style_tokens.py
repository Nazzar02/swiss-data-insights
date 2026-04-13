from dataclasses import dataclass


@dataclass(frozen=True)
class ChartTokens:
    paper_bg: str = "#101a29"
    plot_bg: str = "#152131"
    main_card_bg: str = "rgba(22, 33, 49, 0.96)"
    secondary_card_bg: str = "rgba(20, 31, 46, 0.93)"
    callout_bg: str = "rgba(18, 28, 43, 0.90)"
    border_color: str = "rgba(214, 224, 239, 0.12)"
    grid_color: str = "rgba(214, 224, 239, 0.08)"
    text_primary: str = "#EAF0F7"
    text_secondary: str = "#A5B4C8"
    text_faint: str = "rgba(165, 180, 200, 0.74)"
    primary_series: str = "#7F9EE8"
    secondary_series: str = "#C9B07F"
    tertiary_series: str = "rgba(148, 165, 186, 0.24)"
    forecast_line: str = "rgba(127, 158, 232, 0.78)"
    forecast_fill: str = "rgba(127, 158, 232, 0.12)"
    highlight_color: str = "#E6C88E"
    font_family: str = "Aptos, Segoe UI, Arial, sans-serif"
    title_family: str = "Aptos Display, Avenir Next, Segoe UI, Arial, sans-serif"
    export_width: int = 1800
    export_height: int = 1220
    margin_top: int = 170
    margin_right: int = 70
    margin_bottom: int = 70
    margin_left: int = 82


TOKENS = ChartTokens()
