# src/forecasting/features.py


from __future__ import annotations

from typing import Iterable, Sequence
import pandas as pd

from src.forecasting.calendar_features import add_calendar_features, add_payday_window_flag
from src.forecasting.outlier_flags import flag_iqr_outliers, cap_iqr_outliers


def build_daily_sales_base(
    sales_df: pd.DataFrame,
    date_col: str = "transaction_date",
    sales_col: str = "net_sales",
    quantity_col: str = "quantity",
    transaction_id_col: str = "transaction_id",
    gross_profit_col: str = "gross_profit",
) -> pd.DataFrame:
    """
    Aggregate transaction-level sales data into a daily forecasting base table.

    Output columns may include:
    - transaction_date
    - daily_net_sales
    - daily_units
    - daily_transactions
    - daily_gross_profit
    """
    required = [date_col, sales_col]
    missing = [c for c in required if c not in sales_df.columns]
    if missing:
        raise KeyError(f"Missing required columns for daily sales base: {missing}")

    df = sales_df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])

    agg_dict: dict[str, str | callable] = {
        sales_col: "sum",
    }

    rename_map = {
        sales_col: "daily_net_sales",
    }

    if quantity_col in df.columns:
        agg_dict[quantity_col] = "sum"
        rename_map[quantity_col] = "daily_units"

    if transaction_id_col in df.columns:
        agg_dict[transaction_id_col] = pd.Series.nunique
        rename_map[transaction_id_col] = "daily_transactions"

    if gross_profit_col in df.columns:
        agg_dict[gross_profit_col] = "sum"
        rename_map[gross_profit_col] = "daily_gross_profit"

    daily_df = (
        df.groupby(date_col, dropna=False)
        .agg(agg_dict)
        .reset_index()
        .rename(columns=rename_map)
        .sort_values(date_col)
        .reset_index(drop=True)
    )

    return daily_df


def add_lag_features(
    df: pd.DataFrame,
    target_col: str,
    lags: Sequence[int] = (1, 7, 14),
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add lag features for a target column.
    """
    if copy:
        df = df.copy()

    if target_col not in df.columns:
        raise KeyError(f"'{target_col}' not found in DataFrame")

    for lag in lags:
        df[f"{target_col}_lag_{lag}"] = df[target_col].shift(lag)

    return df


def add_rolling_features(
    df: pd.DataFrame,
    target_col: str,
    windows: Sequence[int] = (7, 14, 30),
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add rolling mean and rolling sum features for a target column.
    """
    if copy:
        df = df.copy()

    if target_col not in df.columns:
        raise KeyError(f"'{target_col}' not found in DataFrame")

    for window in windows:
        df[f"{target_col}_rolling_mean_{window}"] = df[target_col].shift(1).rolling(window=window).mean()
        df[f"{target_col}_rolling_sum_{window}"] = df[target_col].shift(1).rolling(window=window).sum()

    return df


def add_momentum_features(
    df: pd.DataFrame,
    target_col: str,
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add simple momentum features for the target column.
    """
    if copy:
        df = df.copy()

    if target_col not in df.columns:
        raise KeyError(f"'{target_col}' not found in DataFrame")

    df[f"{target_col}_diff_1"] = df[target_col].diff(1)
    df[f"{target_col}_diff_7"] = df[target_col].diff(7)
    df[f"{target_col}_pct_change_1"] = df[target_col].pct_change(1)
    df[f"{target_col}_pct_change_7"] = df[target_col].pct_change(7)

    return df


def add_daily_calendar_features(
    daily_df: pd.DataFrame,
    date_col: str = "transaction_date",
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add calendar and payday-window features to the daily aggregated table.
    """
    if copy:
        daily_df = daily_df.copy()

    daily_df = add_calendar_features(daily_df, date_col=date_col, copy=False)
    daily_df = add_payday_window_flag(daily_df, date_col=date_col, copy=False)

    return daily_df


def add_daily_outlier_features(
    daily_df: pd.DataFrame,
    target_col: str = "daily_net_sales",
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add outlier flag and capped version for the daily target.
    """
    if copy:
        daily_df = daily_df.copy()

    daily_df = flag_iqr_outliers(daily_df, value_col=target_col, flag_col=f"{target_col}_is_outlier", copy=False)
    daily_df = cap_iqr_outliers(daily_df, value_col=target_col, capped_col=f"{target_col}_capped", copy=False)

    return daily_df


def build_forecasting_features(
    sales_df: pd.DataFrame,
    date_col: str = "transaction_date",
    sales_col: str = "net_sales",
) -> pd.DataFrame:
    """
    Build a daily forecasting feature table from raw sales data.

    This is the main sales-only feature engineering entry point.
    """
    daily_df = build_daily_sales_base(
        sales_df=sales_df,
        date_col=date_col,
        sales_col=sales_col,
    )

    daily_df = add_daily_calendar_features(daily_df, date_col=date_col, copy=False)
    daily_df = add_daily_outlier_features(daily_df, target_col="daily_net_sales", copy=False)

    daily_df = add_lag_features(daily_df, target_col="daily_net_sales", lags=(1, 7, 14), copy=False)
    daily_df = add_rolling_features(daily_df, target_col="daily_net_sales", windows=(7, 14, 30), copy=False)
    daily_df = add_momentum_features(daily_df, target_col="daily_net_sales", copy=False)

    return daily_df


def prepare_modeling_frame(
    feature_df: pd.DataFrame,
    target_col: str = "daily_net_sales",
    date_col: str = "transaction_date",
    drop_na: bool = True,
) -> pd.DataFrame:
    """
    Prepare the final modeling frame by dropping rows with missing target/features.
    """
    df = feature_df.copy()

    if date_col not in df.columns:
        raise KeyError(f"'{date_col}' not found in DataFrame")
    if target_col not in df.columns:
        raise KeyError(f"'{target_col}' not found in DataFrame")

    # Keep date column but do not let raw datetime leak into model matrix directly
    if drop_na:
        df = df.dropna().reset_index(drop=True)

    return df