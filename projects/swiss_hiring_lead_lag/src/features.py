from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class AnalysisBundle:
    common_sample: pd.DataFrame
    model_sample: pd.DataFrame
    lag_correlations: pd.DataFrame
    rolling_correlation: pd.DataFrame
    nowcast_inputs: pd.DataFrame
    best_lag: int


def _zscore(series: pd.Series) -> pd.Series:
    std = series.std(ddof=0)
    if pd.isna(std) or np.isclose(std, 0.0):
        return pd.Series(np.zeros(len(series)), index=series.index)
    return (series - series.mean()) / std


def compute_job_tracker_yoy(kof_df: pd.DataFrame, periods: int = 52) -> pd.DataFrame:
    data = kof_df.copy().sort_values("date").reset_index(drop=True)
    data["job_tracker_yoy"] = 100 * data["job_tracker"].pct_change(periods=periods)
    return data


def compute_lagged_correlations(base_frame: pd.DataFrame, max_lag: int = 12) -> pd.DataFrame:
    rows = []
    for lag in range(max_lag + 1):
        sample = base_frame[["job_tracker_yoy", "wea"]].copy()
        sample["wea_lagged"] = sample["wea"].shift(lag)
        sample = sample.dropna(subset=["job_tracker_yoy", "wea_lagged"])
        correlation = sample["wea_lagged"].corr(sample["job_tracker_yoy"]) if len(sample) > 1 else np.nan
        rows.append(
            {
                "lag": lag,
                "correlation": correlation,
                "observations": int(len(sample)),
            }
        )

    lag_correlations = pd.DataFrame(rows)
    lag_correlations["abs_correlation"] = lag_correlations["correlation"].abs()
    return lag_correlations


def compute_rolling_correlation(model_sample: pd.DataFrame, window: int = 52) -> pd.DataFrame:
    rolling = model_sample.loc[:, ["date", "wea_lagged", "job_tracker_yoy"]].copy()
    rolling["rolling_corr"] = rolling["wea_lagged"].rolling(window=window).corr(rolling["job_tracker_yoy"])
    return rolling.loc[:, ["date", "rolling_corr"]].dropna().reset_index(drop=True)


def build_nowcast_inputs(model_sample: pd.DataFrame, best_lag: int, horizon: int = 5) -> pd.DataFrame:
    available_horizon = min(horizon, best_lag, len(model_sample))
    if available_horizon <= 0:
        return pd.DataFrame(columns=["date", "horizon", "wea_lagged", "wea_source_date"])

    last_observed_date = pd.Timestamp(model_sample["date"].iloc[-1])
    source_lookup = model_sample.loc[:, ["date", "wea"]].drop_duplicates(subset="date").set_index("date")["wea"]

    rows = []
    for horizon_step in range(1, available_horizon + 1):
        future_date = last_observed_date + pd.Timedelta(weeks=horizon_step)
        source_date = future_date - pd.Timedelta(weeks=best_lag)
        if source_date not in source_lookup.index:
            continue

        rows.append(
            {
                "date": future_date,
                "horizon": horizon_step,
                "wea_lagged": float(source_lookup.loc[source_date]),
                "wea_source_date": source_date,
            }
        )

    return pd.DataFrame(rows, columns=["date", "horizon", "wea_lagged", "wea_source_date"])


def build_analysis_bundle(
    kof_df: pd.DataFrame,
    wea_df: pd.DataFrame,
    max_lag: int = 12,
) -> AnalysisBundle:
    common_sample = (
        pd.merge(kof_df, wea_df, on="date", how="inner")
        .sort_values("date")
        .reset_index(drop=True)
    )
    if common_sample.empty:
        raise ValueError("The KOF and WEA series do not overlap on a common weekly sample.")

    common_sample["job_tracker_norm"] = _zscore(common_sample["job_tracker"])
    common_sample["wea_norm"] = _zscore(common_sample["wea"])

    kof_yoy = compute_job_tracker_yoy(kof_df)
    lag_base = (
        pd.merge(kof_yoy[["date", "job_tracker_yoy"]], wea_df, on="date", how="inner")
        .sort_values("date")
        .reset_index(drop=True)
    )

    lag_correlations = compute_lagged_correlations(lag_base, max_lag=max_lag)
    valid_correlations = lag_correlations.dropna(subset=["correlation"])
    if valid_correlations.empty:
        raise ValueError("No valid lag correlations could be computed from the common sample.")

    best_lag = int(
        valid_correlations.sort_values(["abs_correlation", "lag"], ascending=[False, True])
        .iloc[0]["lag"]
    )

    model_sample = lag_base.copy()
    model_sample["wea_lagged"] = model_sample["wea"].shift(best_lag)
    model_sample["job_tracker_yoy_lag1"] = model_sample["job_tracker_yoy"].shift(1)
    model_sample = (
        model_sample.dropna(subset=["job_tracker_yoy", "wea_lagged"])
        .reset_index(drop=True)
    )

    if len(model_sample) < 20:
        raise ValueError("The modelling sample is too short after YoY and lag construction.")

    rolling_correlation = compute_rolling_correlation(model_sample, window=52)
    nowcast_inputs = build_nowcast_inputs(model_sample, best_lag=best_lag, horizon=5)

    return AnalysisBundle(
        common_sample=common_sample,
        model_sample=model_sample,
        lag_correlations=lag_correlations,
        rolling_correlation=rolling_correlation,
        nowcast_inputs=nowcast_inputs,
        best_lag=best_lag,
    )
