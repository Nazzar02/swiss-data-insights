from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

from features import build_analysis_bundle
from load_data import find_input_files, infer_reference_weekday, load_kof_job_tracker, load_wea_series
from model import fit_regression_model
from plot_figure import build_premium_figure, export_figures


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = PROJECT_ROOT.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
ROBOT_PATH = REPO_ROOT / "assets" / "robot-smiling.png"


def _load_wea_with_best_alignment(wea_path: Path, kof_df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    reference_weekday = infer_reference_weekday(kof_df["date"])
    wea_df = load_wea_series(wea_path, reference_weekday=reference_weekday)
    overlap = len(pd.merge(kof_df[["date"]], wea_df[["date"]], on="date", how="inner"))
    if overlap > 0:
        return wea_df, reference_weekday

    best_weekday = reference_weekday
    best_overlap = overlap
    best_frame = wea_df
    for weekday in range(1, 8):
        if weekday == reference_weekday:
            continue
        candidate = load_wea_series(wea_path, reference_weekday=weekday)
        candidate_overlap = len(pd.merge(kof_df[["date"]], candidate[["date"]], on="date", how="inner"))
        if candidate_overlap > best_overlap:
            best_overlap = candidate_overlap
            best_weekday = weekday
            best_frame = candidate

    return best_frame, best_weekday


def main() -> int:
    try:
        print("[1/5] Detecting Excel inputs...")
        input_files = find_input_files(DATA_DIR)
        print(f"      KOF file: {input_files['job_tracker'].name}")
        print(f"      WEA file: {input_files['wea'].name}")

        print("[2/5] Loading weekly series...")
        kof_df = load_kof_job_tracker(input_files["job_tracker"])
        wea_df, reference_weekday = _load_wea_with_best_alignment(input_files["wea"], kof_df)
        print(
            "      KOF sample: "
            f"{kof_df['date'].min():%Y-%m-%d} to {kof_df['date'].max():%Y-%m-%d} "
            f"({len(kof_df)} weeks)"
        )
        print(
            "      WEA sample: "
            f"{wea_df['date'].min():%Y-%m-%d} to {wea_df['date'].max():%Y-%m-%d} "
            f"({len(wea_df)} weeks)"
        )
        print(f"      WEA weekday alignment: ISO day {reference_weekday}")

        print("[3/5] Building aligned features and lag correlations...")
        analysis = build_analysis_bundle(kof_df=kof_df, wea_df=wea_df, max_lag=12)
        best_corr = analysis.lag_correlations.set_index("lag").loc[analysis.best_lag, "correlation"]
        print(
            "      Common sample: "
            f"{analysis.common_sample['date'].min():%Y-%m-%d} to "
            f"{analysis.common_sample['date'].max():%Y-%m-%d} "
            f"({len(analysis.common_sample)} weeks)"
        )
        print(f"      Best lag: {analysis.best_lag} weeks (corr = {best_corr:+.3f})")
        print(f"      Illustrative nowcast horizon: {len(analysis.nowcast_inputs)} weeks")

        print("[4/5] Fitting interpretable regression...")
        regression = fit_regression_model(analysis.model_sample)
        print(
            f"      Simple regression coefficient: {regression.slope:+.3f} | "
            f"R2: {regression.r2:.3f}"
        )
        if regression.autoregressive_r2 is not None:
            print(
                f"      AR(1) check R2: {regression.autoregressive_r2:.3f} | "
                f"retained: {'yes' if regression.uses_autoregressive_check else 'no'}"
            )

        print("[5/5] Rendering final figure...")
        figure_en = build_premium_figure(
            analysis=analysis,
            regression=regression,
            robot_path=ROBOT_PATH,
            language="en",
        )
        figure_fr = build_premium_figure(
            analysis=analysis,
            regression=regression,
            robot_path=ROBOT_PATH,
            language="fr",
        )
        outputs = export_figures({"en": figure_en, "fr": figure_fr}, OUTPUT_DIR)
        print(f"      English PNG saved to: {outputs['en_png']}")
        print(f"      English SVG saved to: {outputs['en_svg']}")
        print(f"      French PNG saved to: {outputs['fr_png']}")
        print(f"      French SVG saved to: {outputs['fr_svg']}")
        print("Done.")
        return 0
    except Exception as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
