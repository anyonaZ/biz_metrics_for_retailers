# src/forecasting/models.py


from __future__ import annotations

from typing import Dict, List, Tuple
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression


def get_feature_columns(
    df: pd.DataFrame,
    target_col: str,
    date_col: str = "transaction_date",
    exclude_cols: list[str] | None = None,
) -> list[str]:
    """
    Return model feature columns, excluding target/date and non-numeric fields.
    """
    exclude = set(exclude_cols or [])
    exclude.update({target_col, date_col})

    numeric_cols = df.select_dtypes(include=["number", "bool"]).columns.tolist()
    feature_cols = [col for col in numeric_cols if col not in exclude]
    return feature_cols


def build_xy(
    df: pd.DataFrame,
    target_col: str,
    date_col: str = "transaction_date",
    exclude_cols: list[str] | None = None,
) -> tuple[pd.DataFrame, pd.Series, list[str]]:
    """
    Build X and y for modeling.
    """
    feature_cols = get_feature_columns(
        df=df,
        target_col=target_col,
        date_col=date_col,
        exclude_cols=exclude_cols,
    )

    if not feature_cols:
        raise ValueError("No numeric feature columns available for modeling.")

    X = df[feature_cols].copy()
    y = df[target_col].copy()

    return X, y, feature_cols


def train_linear_regression(
    train_df: pd.DataFrame,
    target_col: str = "daily_net_sales",
    date_col: str = "transaction_date",
) -> dict:
    """
    Train a linear regression model.
    """
    X_train, y_train, feature_cols = build_xy(train_df, target_col=target_col, date_col=date_col)

    model = LinearRegression()
    model.fit(X_train, y_train)

    return {
        "model_name": "linear_regression",
        "model": model,
        "feature_cols": feature_cols,
    }


def train_random_forest(
    train_df: pd.DataFrame,
    target_col: str = "daily_net_sales",
    date_col: str = "transaction_date",
    random_state: int = 42,
    n_estimators: int = 300,
    max_depth: int | None = 8,
) -> dict:
    """
    Train a random forest regressor.
    """
    X_train, y_train, feature_cols = build_xy(train_df, target_col=target_col, date_col=date_col)

    model = RandomForestRegressor(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    return {
        "model_name": "random_forest",
        "model": model,
        "feature_cols": feature_cols,
    }


def predict_with_model(
    model_bundle: dict,
    df: pd.DataFrame,
) -> pd.Series:
    """
    Generate predictions using a trained model bundle.
    """
    model = model_bundle["model"]
    feature_cols = model_bundle["feature_cols"]

    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing feature columns for prediction: {missing}")

    X = df[feature_cols].copy()
    preds = model.predict(X)
    return pd.Series(preds, index=df.index, name="prediction")


def naive_previous_day_forecast(
    df: pd.DataFrame,
    target_col: str = "daily_net_sales",
) -> pd.Series:
    """
    Naive baseline: forecast equals previous day's actual value.
    """
    if target_col not in df.columns:
        raise KeyError(f"'{target_col}' not found in DataFrame")

    return df[target_col].shift(1).rename("prediction")


def seasonal_weekly_naive_forecast(
    df: pd.DataFrame,
    target_col: str = "daily_net_sales",
) -> pd.Series:
    """
    Seasonal naive baseline: forecast equals value from 7 days earlier.
    """
    if target_col not in df.columns:
        raise KeyError(f"'{target_col}' not found in DataFrame")

    return df[target_col].shift(7).rename("prediction")


def get_feature_importance_df(model_bundle: dict) -> pd.DataFrame:
    """
    Extract feature importance or coefficients where available.
    """
    model = model_bundle["model"]
    feature_cols = model_bundle["feature_cols"]

    if hasattr(model, "feature_importances_"):
        importance = pd.DataFrame({
            "feature": feature_cols,
            "importance": model.feature_importances_,
        }).sort_values("importance", ascending=False).reset_index(drop=True)
        return importance

    if hasattr(model, "coef_"):
        coef = pd.DataFrame({
            "feature": feature_cols,
            "importance": model.coef_,
        })
        coef["abs_importance"] = coef["importance"].abs()
        coef = coef.sort_values("abs_importance", ascending=False).drop(columns=["abs_importance"]).reset_index(drop=True)
        return coef

    return pd.DataFrame(columns=["feature", "importance"])