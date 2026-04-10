# src/forecasting/evaluation.py


from __future__ import annotations

from typing import Dict
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error


def safe_mape(y_true: pd.Series, y_pred: pd.Series) -> float:
    """
    Compute MAPE safely, ignoring zero actuals.
    """
    y_true = pd.Series(y_true).astype(float)
    y_pred = pd.Series(y_pred).astype(float)

    mask = y_true != 0
    if mask.sum() == 0:
        return float("nan")

    return float((np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])).mean() * 100)


def regression_metrics(y_true: pd.Series, y_pred: pd.Series) -> dict:
    """
    Return common regression metrics.
    """
    y_true = pd.Series(y_true).astype(float)
    y_pred = pd.Series(y_pred).astype(float)

    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "mape": safe_mape(y_true, y_pred),
    }


def build_prediction_frame(
    df: pd.DataFrame,
    actual_col: str,
    pred_col: str = "prediction",
    date_col: str = "transaction_date",
) -> pd.DataFrame:
    """
    Build a diagnostics frame with residuals and error columns.
    """
    if actual_col not in df.columns:
        raise KeyError(f"'{actual_col}' not found in DataFrame")
    if pred_col not in df.columns:
        raise KeyError(f"'{pred_col}' not found in DataFrame")

    out = df.copy()

    if date_col in out.columns:
        out[date_col] = pd.to_datetime(out[date_col], errors="coerce")

    out["residual"] = out[actual_col] - out[pred_col]
    out["abs_error"] = out["residual"].abs()
    out["pct_error"] = np.where(
        out[actual_col] != 0,
        (out["residual"] / out[actual_col]) * 100,
        np.nan,
    )

    return out


def compare_model_predictions(
    actual_df: pd.DataFrame,
    actual_col: str,
    prediction_dict: Dict[str, pd.Series],
) -> pd.DataFrame:
    """
    Compare multiple prediction series against actual values.
    """
    rows = []

    for model_name, pred_series in prediction_dict.items():
        compare_df = pd.DataFrame({
            "actual": actual_df[actual_col],
            "prediction": pred_series,
        }).dropna()

        if compare_df.empty:
            rows.append({
                "model_name": model_name,
                "mae": np.nan,
                "rmse": np.nan,
                "mape": np.nan,
            })
            continue

        metrics = regression_metrics(compare_df["actual"], compare_df["prediction"])
        rows.append({
            "model_name": model_name,
            **metrics,
        })

    return pd.DataFrame(rows).sort_values(["rmse", "mae"], ascending=[True, True]).reset_index(drop=True)