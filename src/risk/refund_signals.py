# src/risk/refund_signals.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.business_thresholds import BUSINESS_THRESHOLDS


def refund_overview(
    returns_df: pd.DataFrame,
    sales_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    High-level return and refund KPIs.
    """
    if returns_df is None or returns_df.empty:
        return pd.DataFrame()

    refund_count = returns_df["return_id"].nunique() if "return_id" in returns_df.columns else len(returns_df)
    total_refund_amount = returns_df["refund_amount"].sum() if "refund_amount" in returns_df.columns else np.nan
    total_return_qty = returns_df["qty_returned"].sum() if "qty_returned" in returns_df.columns else np.nan

    total_sales_revenue = sales_df["net_sales"].sum() if sales_df is not None and "net_sales" in sales_df.columns else np.nan
    refund_rate_value = (
        total_refund_amount / total_sales_revenue
        if pd.notna(total_refund_amount) and pd.notna(total_sales_revenue) and total_sales_revenue != 0
        else np.nan
    )

    return pd.DataFrame([{
        "refund_count": refund_count,
        "total_refund_amount": total_refund_amount,
        "total_return_qty": total_return_qty,
        "refund_rate_value": refund_rate_value,
    }])


def refunds_by_group(
    returns_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """
    Aggregate refund behavior by SKU, branch, cashier, or reason.
    """
    if returns_df is None or returns_df.empty or group_col not in returns_df.columns:
        return pd.DataFrame()

    agg_map = {}
    if "return_id" in returns_df.columns:
        agg_map["return_id"] = "nunique"
    if "qty_returned" in returns_df.columns:
        agg_map["qty_returned"] = "sum"
    if "refund_amount" in returns_df.columns:
        agg_map["refund_amount"] = "sum"

    grouped = (
        returns_df.groupby(group_col, dropna=False)
        .agg(agg_map)
        .reset_index()
        .rename(columns={
            "return_id": "refund_count",
            "qty_returned": "total_return_qty",
            "refund_amount": "total_refund_amount",
        })
    )

    if "total_refund_amount" in grouped.columns:
        grouped = grouped.sort_values("total_refund_amount", ascending=False)

    return grouped


def suspicious_refund_patterns(
    returns_df: pd.DataFrame,
    sales_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Flag refund patterns by cashier and SKU using threshold-based logic.
    """
    if returns_df is None or returns_df.empty:
        return pd.DataFrame()

    risk_frames = []

    if "cashier_id" in returns_df.columns:
        cashier_refunds = refunds_by_group(returns_df, "cashier_id")
        cashier_refunds["risk_dimension"] = "cashier"
        risk_frames.append(cashier_refunds)

    if "sku" in returns_df.columns:
        sku_refunds = refunds_by_group(returns_df, "sku")
        sku_refunds["risk_dimension"] = "sku"
        risk_frames.append(sku_refunds)

    if "branch_id" in returns_df.columns:
        branch_refunds = refunds_by_group(returns_df, "branch_id")
        branch_refunds["risk_dimension"] = "branch"
        risk_frames.append(branch_refunds)

    if not risk_frames:
        return pd.DataFrame()

    risk_df = pd.concat(risk_frames, ignore_index=True)

    warning_threshold = BUSINESS_THRESHOLDS["returns"]["warning_return_rate"]
    critical_threshold = BUSINESS_THRESHOLDS["returns"]["critical_return_rate"]

    if "total_refund_amount" in risk_df.columns and risk_df["total_refund_amount"].notna().any():
        q_warn = risk_df["total_refund_amount"].quantile(1 - warning_threshold)
        q_crit = risk_df["total_refund_amount"].quantile(1 - critical_threshold)
    else:
        q_warn = np.nan
        q_crit = np.nan

    risk_df["refund_risk_label"] = np.select(
        [
            risk_df["total_refund_amount"].fillna(0) >= q_warn if pd.notna(q_warn) else False,
            risk_df["total_refund_amount"].fillna(0) >= q_crit if pd.notna(q_crit) else False,
        ],
        [
            "warning",
            "critical",
        ],
        default="normal",
    )

    risk_df = risk_df.sort_values("total_refund_amount", ascending=False)
    return risk_df