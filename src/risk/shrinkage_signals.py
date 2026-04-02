# src/risk/shrinkage_signals.py


from __future__ import annotations

import pandas as pd
import numpy as np

from config.business_thresholds import BUSINESS_THRESHOLDS


def compute_shrinkage_indicators(inventory_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build row-level shrinkage indicators from inventory data.
    """
    if inventory_df is None or inventory_df.empty:
        return pd.DataFrame()

    df = inventory_df.copy()

    for col in ["damaged_qty", "expired_qty", "adjusted_qty", "closing_qty", "stock_value_cost"]:
        if col not in df.columns:
            df[col] = np.nan

    df["damage_expiry_qty"] = df["damaged_qty"].fillna(0) + df["expired_qty"].fillna(0)

    if "stock_value_cost" in df.columns and "closing_qty" in df.columns:
        df["est_unit_cost"] = np.where(
            df["closing_qty"].fillna(0) != 0,
            df["stock_value_cost"] / df["closing_qty"],
            np.nan,
        )
    else:
        df["est_unit_cost"] = np.nan

    df["damage_expiry_value_est"] = df["damage_expiry_qty"] * df["est_unit_cost"]
    df["adjustment_abs_qty"] = df["adjusted_qty"].fillna(0).abs()

    df["shrinkage_risk_flag"] = (
        (df["damage_expiry_qty"].fillna(0) > 0) |
        (df["adjustment_abs_qty"].fillna(0) > 0) |
        (df.get("flag_negative_closing_qty", False))
    )

    return df


def shrinkage_hotspots_by_group(
    inventory_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """
    Aggregate shrinkage indicators by branch, category, department, or SKU.
    """
    if inventory_df is None or inventory_df.empty or group_col not in inventory_df.columns:
        return pd.DataFrame()

    df = compute_shrinkage_indicators(inventory_df)

    agg_map = {}
    for col in ["damage_expiry_qty", "damage_expiry_value_est", "adjustment_abs_qty", "closing_qty"]:
        if col in df.columns:
            agg_map[col] = "sum"

    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(agg_map)
        .reset_index()
    )

    if {"damage_expiry_qty", "closing_qty"}.issubset(grouped.columns):
        grouped["damage_expiry_rate_vs_stock"] = np.where(
            grouped["closing_qty"].fillna(0) != 0,
            grouped["damage_expiry_qty"] / grouped["closing_qty"],
            np.nan,
        )

    warning_threshold = BUSINESS_THRESHOLDS["shrinkage"]["warning_shrinkage_pct"]
    critical_threshold = BUSINESS_THRESHOLDS["shrinkage"]["critical_shrinkage_pct"]

    grouped["shrinkage_severity"] = np.select(
        [
            grouped["damage_expiry_rate_vs_stock"].fillna(0) >= critical_threshold,
            grouped["damage_expiry_rate_vs_stock"].fillna(0) >= warning_threshold,
        ],
        [
            "critical",
            "warning",
        ],
        default="normal",
    )

    sort_col = "damage_expiry_value_est" if "damage_expiry_value_est" in grouped.columns else grouped.columns[-1]
    grouped = grouped.sort_values(sort_col, ascending=False)

    return grouped


def suspicious_inventory_adjustments(inventory_df: pd.DataFrame) -> pd.DataFrame:
    """
    Identify rows with unusually large stock adjustments.
    """
    if inventory_df is None or inventory_df.empty:
        return pd.DataFrame()

    df = compute_shrinkage_indicators(inventory_df)

    if "adjustment_abs_qty" not in df.columns:
        return pd.DataFrame()

    threshold = df["adjustment_abs_qty"].quantile(0.90) if df["adjustment_abs_qty"].notna().any() else np.nan

    suspicious = df[df["adjustment_abs_qty"].fillna(0) >= threshold].copy() if pd.notna(threshold) else df.iloc[0:0].copy()
    suspicious = suspicious.sort_values("adjustment_abs_qty", ascending=False)

    return suspicious