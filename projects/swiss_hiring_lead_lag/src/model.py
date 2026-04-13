from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


@dataclass
class RegressionSummary:
    sample: pd.DataFrame
    slope: float
    intercept: float
    r2: float
    correlation: float
    residual_std: float
    uses_autoregressive_check: bool
    autoregressive_r2: float | None
    autoregressive_wea_coef: float | None
    autoregressive_y_lag_coef: float | None


def fit_regression_model(
    model_sample: pd.DataFrame,
    autoregressive_gain_threshold: float = 0.03,
) -> RegressionSummary:
    required_columns = {"wea_lagged", "job_tracker_yoy"}
    missing_columns = required_columns.difference(model_sample.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing regression inputs: {missing}")

    sample = (
        model_sample.dropna(subset=["wea_lagged", "job_tracker_yoy"])
        .copy()
        .reset_index(drop=True)
    )
    if len(sample) < 8:
        raise ValueError("Not enough observations to fit the regression model.")

    x = sample[["wea_lagged"]].to_numpy()
    y = sample["job_tracker_yoy"].to_numpy()

    base_model = LinearRegression()
    base_model.fit(x, y)

    slope = float(base_model.coef_[0])
    intercept = float(base_model.intercept_)
    r2 = float(base_model.score(x, y))
    correlation = float(sample["wea_lagged"].corr(sample["job_tracker_yoy"]))
    fitted = intercept + slope * sample["wea_lagged"]
    residual_std = float(np.sqrt(np.mean(np.square(sample["job_tracker_yoy"] - fitted))))

    uses_autoregressive_check = False
    autoregressive_r2 = None
    autoregressive_wea_coef = None
    autoregressive_y_lag_coef = None

    if "job_tracker_yoy_lag1" in model_sample.columns:
        ar_sample = (
            model_sample.dropna(subset=["wea_lagged", "job_tracker_yoy", "job_tracker_yoy_lag1"])
            .copy()
            .reset_index(drop=True)
        )
        if len(ar_sample) >= max(12, int(len(sample) * 0.8)):
            ar_x = ar_sample[["wea_lagged", "job_tracker_yoy_lag1"]].to_numpy()
            ar_y = ar_sample["job_tracker_yoy"].to_numpy()
            ar_model = LinearRegression()
            ar_model.fit(ar_x, ar_y)

            autoregressive_r2 = float(ar_model.score(ar_x, ar_y))
            autoregressive_wea_coef = float(ar_model.coef_[0])
            autoregressive_y_lag_coef = float(ar_model.coef_[1])
            if (
                autoregressive_r2 >= r2 + autoregressive_gain_threshold
                and np.sign(autoregressive_wea_coef) == np.sign(slope)
            ):
                uses_autoregressive_check = True

    return RegressionSummary(
        sample=sample,
        slope=slope,
        intercept=intercept,
        r2=r2,
        correlation=correlation,
        residual_std=residual_std,
        uses_autoregressive_check=uses_autoregressive_check,
        autoregressive_r2=autoregressive_r2,
        autoregressive_wea_coef=autoregressive_wea_coef,
        autoregressive_y_lag_coef=autoregressive_y_lag_coef,
    )
