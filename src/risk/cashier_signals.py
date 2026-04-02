# src/risk/cashier_signals.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.business_thresholds import BUSINESS_THRESHOLDS


def cashier_activity_summary(
    sales_df: pd.DataFrame,
    returns_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Summarize cashier performance and risk indicators.
    """
    if sales_df is None or sales_df.empty or "cashier_id" not in sales_df.columns:
        return pd.DataFrame()

    df = sales_df.copy()

    agg_map = {}
    if "transaction_id" in df.columns:
        agg_map["transaction_id"] = "nunique"
    if "net_sales" in df.columns:
        agg_map["net_sales"] = "sum"
    if "gross_profit" in df.columns:
        agg_map["gross_profit"] = "sum"
    if "discount_amount" in df.columns:
        agg_map["discount_amount"] = "sum"
    if "void_flag" in df.columns:
        agg_map["void_flag"] = "sum"

    cashier_df = (
        df.groupby("cashier_id", dropna=False)
        .agg(agg_map)
        .reset_index()
        .rename(columns={
            "transaction_id": "transaction_count",
            "net_sales": "total_revenue",
            "gross_profit": "total_gross_profit",
            "discount_amount": "total_discount_amount",
            "void_flag": "void_count",
        })
    )

    if {"total_discount_amount", "total_revenue"}.issubset(cashier_df.columns):
        cashier_df["discount_rate"] = np.where(
            cashier_df["total_revenue"].fillna(0) != 0,
            cashier_df["total_discount_amount"] / cashier_df["total_revenue"],
            np.nan,
        )

    if {"void_count", "transaction_count"}.issubset(cashier_df.columns):
        cashier_df["void_rate"] = np.where(
            cashier_df["transaction_count"].fillna(0) != 0,
            cashier_df["void_count"] / cashier_df["transaction_count"],
            np.nan,
        )

    if returns_df is not None and not returns_df.empty and "cashier_id" in returns_df.columns:
        refund_summary = (
            returns_df.groupby("cashier_id", dropna=False)
            .agg(
                refund_count=("return_id", "nunique") if "return_id" in returns_df.columns else ("cashier_id", "count"),
                total_refund_amount=("refund_amount", "sum") if "refund_amount" in returns_df.columns else ("cashier_id", "count"),
            )
            .reset_index()
        )
        cashier_df = cashier_df.merge(refund_summary, on="cashier_id", how="left")
    else:
        cashier_df["refund_count"] = np.nan
        cashier_df["total_refund_amount"] = np.nan

    if {"refund_count", "transaction_count"}.issubset(cashier_df.columns):
        cashier_df["refund_rate"] = np.where(
            cashier_df["transaction_count"].fillna(0) != 0,
            cashier_df["refund_count"] / cashier_df["transaction_count"],
            np.nan,
        )

    return cashier_df


def cashier_risk_flags(
    sales_df: pd.DataFrame,
    returns_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Apply warning and critical thresholds to cashier behavior.
    """
    cashier_df = cashier_activity_summary(sales_df, returns_df)

    if cashier_df.empty:
        return cashier_df

    rules = BUSINESS_THRESHOLDS["cashier_risk"]

    cashier_df["discount_risk_flag"] = cashier_df["discount_rate"].fillna(0) >= rules["discount_rate_warning"]
    cashier_df["void_risk_flag"] = cashier_df["void_rate"].fillna(0) >= rules["void_rate_warning"]
    cashier_df["refund_risk_flag"] = cashier_df["refund_rate"].fillna(0) >= rules["refund_rate_warning"]

    cashier_df["cashier_risk_score"] = (
        cashier_df["discount_risk_flag"].astype(int) +
        cashier_df["void_risk_flag"].astype(int) +
        cashier_df["refund_risk_flag"].astype(int)
    )

    cashier_df["cashier_risk_label"] = np.select(
        [
            cashier_df["cashier_risk_score"] >= 3,
            cashier_df["cashier_risk_score"] == 2,
            cashier_df["cashier_risk_score"] == 1,
        ],
        [
            "critical",
            "warning",
            "watchlist",
        ],
        default="normal",
    )

    cashier_df = cashier_df.sort_values(
        ["cashier_risk_score", "total_refund_amount", "total_discount_amount"],
        ascending=[False, False, False],
    )

    return cashier_df