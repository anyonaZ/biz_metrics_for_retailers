# src/risk/pricing_signals.py


from __future__ import annotations

import pandas as pd
import numpy as np

from config.business_thresholds import BUSINESS_THRESHOLDS


def pricing_variance_signals(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Compare actual unit price to standard price where available.
    """
    if sales_df is None or sales_df.empty or "unit_price" not in sales_df.columns:
        return pd.DataFrame()

    df = sales_df.copy()

    if "standard_price" not in df.columns:
        df["standard_price"] = np.nan

    df["price_variance_pct"] = np.where(
        df["standard_price"].fillna(0) != 0,
        (df["unit_price"] - df["standard_price"]) / df["standard_price"],
        np.nan,
    )

    warn = BUSINESS_THRESHOLDS["pricing"]["price_variance_warning_pct"]
    crit = BUSINESS_THRESHOLDS["pricing"]["price_variance_critical_pct"]

    df["pricing_risk_label"] = np.select(
        [
            df["price_variance_pct"].fillna(0) <= -crit,
            df["price_variance_pct"].fillna(0) <= -warn,
        ],
        [
            "critical",
            "warning",
        ],
        default="normal",
    )

    return df.sort_values("price_variance_pct")


def pricing_anomalies_by_group(
    sales_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """
    Aggregate pricing variance by SKU, branch, or cashier.
    """
    df = pricing_variance_signals(sales_df)

    if df.empty or group_col not in df.columns:
        return pd.DataFrame()

    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(
            avg_price_variance_pct=("price_variance_pct", "mean"),
            transaction_count=("transaction_id", "nunique") if "transaction_id" in df.columns else ("price_variance_pct", "count"),
            warning_count=("pricing_risk_label", lambda x: (x == "warning").sum()),
            critical_count=("pricing_risk_label", lambda x: (x == "critical").sum()),
            total_discount_amount=("discount_amount", "sum") if "discount_amount" in df.columns else ("price_variance_pct", "count"),
        )
        .reset_index()
    )

    grouped["pricing_risk_score"] = grouped["warning_count"] + (2 * grouped["critical_count"])
    grouped = grouped.sort_values(["pricing_risk_score", "avg_price_variance_pct"], ascending=[False, True])

    return grouped