# src/risk/stock_variance_signals.py

from __future__ import annotations

import pandas as pd
import numpy as np


def stock_variance_base(inventory_df: pd.DataFrame) -> pd.DataFrame:
    """
    Create foundational stock variance signals from inventory records.
    """
    if inventory_df is None or inventory_df.empty:
        return pd.DataFrame()

    df = inventory_df.copy()

    for col in ["opening_qty", "received_qty", "sold_qty", "returned_qty", "adjusted_qty", "closing_qty"]:
        if col not in df.columns:
            df[col] = np.nan

    df["expected_closing_qty"] = (
        df["opening_qty"].fillna(0) +
        df["received_qty"].fillna(0) -
        df["sold_qty"].fillna(0) +
        df["returned_qty"].fillna(0) +
        df["adjusted_qty"].fillna(0)
    )

    df["stock_variance_qty"] = df["closing_qty"] - df["expected_closing_qty"]

    df["variance_abs_qty"] = df["stock_variance_qty"].abs()
    df["negative_stock_flag"] = df["closing_qty"].fillna(0) < 0
    df["variance_flag"] = df["variance_abs_qty"].fillna(0) > 0

    return df


def suspicious_stock_variances(inventory_df: pd.DataFrame) -> pd.DataFrame:
    """
    Find rows with unusually large stock variance.
    """
    df = stock_variance_base(inventory_df)

    if df.empty or "variance_abs_qty" not in df.columns:
        return pd.DataFrame()

    threshold = df["variance_abs_qty"].quantile(0.90) if df["variance_abs_qty"].notna().any() else np.nan
    suspicious = df[df["variance_abs_qty"].fillna(0) >= threshold].copy() if pd.notna(threshold) else df.iloc[0:0].copy()

    suspicious = suspicious.sort_values("variance_abs_qty", ascending=False)
    return suspicious


def stock_variance_by_group(
    inventory_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """
    Aggregate stock variance by branch, SKU, category, or department.
    """
    df = stock_variance_base(inventory_df)

    if df.empty or group_col not in df.columns:
        return pd.DataFrame()

    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(
            total_variance_abs_qty=("variance_abs_qty", "sum"),
            total_negative_stock_rows=("negative_stock_flag", "sum"),
            variance_row_count=("variance_flag", "sum"),
            closing_qty=("closing_qty", "sum"),
        )
        .reset_index()
    )

    grouped["variance_rate_vs_stock"] = np.where(
        grouped["closing_qty"].fillna(0) != 0,
        grouped["total_variance_abs_qty"] / grouped["closing_qty"].abs(),
        np.nan,
    )

    grouped = grouped.sort_values(
        ["total_variance_abs_qty", "total_negative_stock_rows"],
        ascending=[False, False],
    )

    return grouped