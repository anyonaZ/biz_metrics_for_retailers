# src/forecasting/outlier_flags.py


from __future__ import annotations

import pandas as pd


def flag_iqr_outliers(
    df: pd.DataFrame,
    value_col: str,
    flag_col: str = "is_outlier_iqr",
    copy: bool = True,
) -> pd.DataFrame:
    """
    Flag outliers using the IQR rule.

    This does not delete or replace values.
    It only flags them, which is safer for business analysis.
    """
    if copy:
        df = df.copy()

    if value_col not in df.columns:
        raise KeyError(f"'{value_col}' not found in DataFrame")

    series = pd.to_numeric(df[value_col], errors="coerce")

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    df[flag_col] = ((series < lower) | (series > upper)).astype(int)
    return df


def cap_iqr_outliers(
    df: pd.DataFrame,
    value_col: str,
    capped_col: str | None = None,
    copy: bool = True,
) -> pd.DataFrame:
    """
    Cap outliers using IQR thresholds for modeling purposes.

    Keeps original column untouched unless capped_col == value_col.
    """
    if copy:
        df = df.copy()

    if value_col not in df.columns:
        raise KeyError(f"'{value_col}' not found in DataFrame")

    capped_col = capped_col or f"{value_col}_capped"

    series = pd.to_numeric(df[value_col], errors="coerce")

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    df[capped_col] = series.clip(lower=lower, upper=upper)
    return df