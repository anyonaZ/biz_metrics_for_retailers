# src/forecasting/pipeline.py


from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from src.forecasting.features import (
    build_forecasting_features,
    prepare_modeling_frame,
)
from src.forecasting.splitters import (
    time_train_test_split,
    time_split_by_date,
)
from src.forecasting.models import (
    train_linear_regression,
    train_random_forest,
    predict_with_model,
    naive_previous_day_forecast,
    seasonal_weekly_naive_forecast,
    get_feature_importance_df,
)
from src.forecasting.evaluation import (
    compare_model_predictions,
    build_prediction_frame,
)


def run_sales_forecast_pipeline(
    sales_df: pd.DataFrame,
    date_col: str = "transaction_date",
    sales_col: str = "net_sales",
    target_col: str = "daily_net_sales",
    split_mode: str = "fraction",
    test_size: float = 0.2,
    split_date: Optional[str] = None,
    forecast_horizon: int = 7,
    random_state: int = 42,
) -> Dict[str, Any]:
    """
    Run the full sales forecasting pipeline in sales-only mode.
    """
    if sales_df is None or sales_df.empty:
        raise ValueError("sales_df is empty. Cannot run forecasting pipeline.")

    feature_df = build_forecasting_features(
        sales_df=sales_df,
        date_col=date_col,
        sales_col=sales_col,
    )

    model_df = prepare_modeling_frame(
        feature_df=feature_df,
        target_col=target_col,
        date_col=date_col,
        drop_na=True,
    )

    if model_df.empty:
        raise ValueError("Modeling frame is empty after feature engineering.")

    if split_mode == "date":
        if split_date is None:
            raise ValueError("split_date must be provided when split_mode='date'")
        train_df, test_df = time_split_by_date(
            df=model_df,
            date_col=date_col,
            split_date=split_date,
            sort=True,
        )
    else:
        train_df, test_df = time_train_test_split(
            df=model_df,
            date_col=date_col,
            test_size=test_size,
            sort=True,
        )

    if train_df.empty or test_df.empty:
        raise ValueError("Train or test split is empty. Adjust split parameters.")

    naive_test_pred = naive_previous_day_forecast(test_df, target_col=target_col)
    seasonal_test_pred = seasonal_weekly_naive_forecast(test_df, target_col=target_col)

    linear_bundle = train_linear_regression(
        train_df=train_df,
        target_col=target_col,
        date_col=date_col,
    )

    rf_bundle = train_random_forest(
        train_df=train_df,
        target_col=target_col,
        date_col=date_col,
        random_state=random_state,
    )

    linear_test_pred = predict_with_model(linear_bundle, test_df)
    rf_test_pred = predict_with_model(rf_bundle, test_df)

    prediction_dict = {
        "naive_previous_day": naive_test_pred,
        "seasonal_weekly_naive": seasonal_test_pred,
        "linear_regression": linear_test_pred,
        "random_forest": rf_test_pred,
    }

    model_comparison_df = compare_model_predictions(
        actual_df=test_df,
        actual_col=target_col,
        prediction_dict=prediction_dict,
    )

    if model_comparison_df.empty:
        raise ValueError("Model comparison table is empty.")

    best_model_name = model_comparison_df.iloc[0]["model_name"]

    model_bundles = {
        "linear_regression": linear_bundle,
        "random_forest": rf_bundle,
    }

    best_model_bundle = model_bundles.get(best_model_name)
    best_test_pred = prediction_dict[best_model_name]

    diagnostics_df = test_df[[date_col, target_col]].copy()
    diagnostics_df["prediction"] = best_test_pred.values
    diagnostics_df = build_prediction_frame(
        diagnostics_df,
        actual_col=target_col,
        pred_col="prediction",
        date_col=date_col,
    )

    if best_model_bundle is not None:
        feature_importance_df = get_feature_importance_df(best_model_bundle)
    else:
        feature_importance_df = pd.DataFrame(columns=["feature", "importance"])

    forecast_df = build_future_forecast_frame(
        history_df=model_df,
        best_model_name=best_model_name,
        best_model_bundle=best_model_bundle,
        target_col=target_col,
        date_col=date_col,
        forecast_horizon=forecast_horizon,
    )

    return {
        "feature_df": feature_df,
        "model_df": model_df,
        "train_df": train_df,
        "test_df": test_df,
        "model_comparison_df": model_comparison_df,
        "best_model_name": best_model_name,
        "best_model_bundle": best_model_bundle,
        "diagnostics_df": diagnostics_df,
        "feature_importance_df": feature_importance_df,
        "forecast_df": forecast_df,
    }


def build_future_forecast_frame(
    history_df: pd.DataFrame,
    best_model_name: str,
    best_model_bundle: Optional[dict],
    target_col: str = "daily_net_sales",
    date_col: str = "transaction_date",
    forecast_horizon: int = 7,
) -> pd.DataFrame:
    """
    Produce a simple forward forecast table.
    """
    if history_df.empty:
        return pd.DataFrame(columns=[date_col, "forecast"])

    work_df = history_df.copy()
    work_df[date_col] = pd.to_datetime(work_df[date_col], errors="coerce")
    work_df = work_df.sort_values(date_col).reset_index(drop=True)

    last_date = work_df[date_col].max()
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=forecast_horizon, freq="D")

    last_value = float(work_df[target_col].iloc[-1]) if target_col in work_df.columns else 0.0

    if best_model_name == "naive_previous_day":
        forecast_values = [last_value] * forecast_horizon

    elif best_model_name == "seasonal_weekly_naive":
        recent_week = work_df[target_col].tail(7).tolist() if target_col in work_df.columns else [last_value]
        if not recent_week:
            recent_week = [last_value]
        forecast_values = [float(recent_week[i % len(recent_week)]) for i in range(forecast_horizon)]

    else:
        if target_col in work_df.columns:
            recent_mean = float(work_df[target_col].tail(7).mean())
        else:
            recent_mean = last_value
        forecast_values = [recent_mean] * forecast_horizon

    forecast_df = pd.DataFrame({
        date_col: future_dates,
        "forecast": forecast_values,
        "forecast_model": best_model_name,
    })

    return forecast_df


def save_forecast_outputs(
    pipeline_result: Dict[str, Any],
    tables_dir: Path,
) -> Dict[str, Path]:
    """
    Save forecast outputs to CSV files.
    """
    tables_dir.mkdir(parents=True, exist_ok=True)

    output_paths: Dict[str, Path] = {}

    save_map = {
        "model_comparison_df": "model_comparison.csv",
        "diagnostics_df": "forecast_diagnostics.csv",
        "feature_importance_df": "feature_importance.csv",
        "forecast_df": "daily_sales_forecast.csv",
    }

    for key, filename in save_map.items():
        df = pipeline_result.get(key)
        if isinstance(df, pd.DataFrame):
            out_path = tables_dir / filename
            df.to_csv(out_path, index=False)
            output_paths[key] = out_path

    return output_paths