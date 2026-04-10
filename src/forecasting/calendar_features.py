# src/forecasting/calendar_features.py


from __future__ import annotations

from typing import Optional
import pandas as pd


def add_calendar_features(
    df: pd.DataFrame,
    date_col: str = "transaction_date",
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add calendar-based features from a date column.

    Works in sales-only mode.
    Does not depend on inventory, products, or other optional datasets.
    """
    if copy:
        df = df.copy()

    if date_col not in df.columns:
        raise KeyError(f"'{date_col}' not found in DataFrame")

    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    df["year"] = df[date_col].dt.year
    df["quarter"] = df[date_col].dt.quarter
    df["month"] = df[date_col].dt.month
    df["month_name"] = df[date_col].dt.month_name()
    df["day"] = df[date_col].dt.day
    df["day_of_week"] = df[date_col].dt.dayofweek
    df["day_name"] = df[date_col].dt.day_name()
    df["week_of_year"] = df[date_col].dt.isocalendar().week.astype("Int64")
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)
    df["is_month_start"] = df[date_col].dt.is_month_start.astype(int)
    df["is_month_end"] = df[date_col].dt.is_month_end.astype(int)

    return df


def add_payday_window_flag(
    df: pd.DataFrame,
    date_col: str = "transaction_date",
    start_day: int = 25,
    end_day: int = 5,
    copy: bool = True,
) -> pd.DataFrame:
    """
    Add a payday window flag.

    Example:
    - marks 25th to end-of-month
    - and 1st to 5th of the next month

    Useful for supermarket demand pattern analysis.
    """
    if copy:
        df = df.copy()

    if date_col not in df.columns:
        raise KeyError(f"'{date_col}' not found in DataFrame")

    dt = pd.to_datetime(df[date_col], errors="coerce")
    day = dt.dt.day

    df["payday_window_flag"] = ((day >= start_day) | (day <= end_day)).astype(int)
    return df
