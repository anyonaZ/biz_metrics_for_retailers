# src/metrics/margin_metrics.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.business_thresholds import BUSINESS_THRESHOLDS


def margin_overview(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    High-level margin KPIs.
    """
    if sales_df is None or sales_df.empty:
        return pd.DataFrame()

    total_revenue = sales_df["net_sales"].sum() if "net_sales" in sales_df.columns else np.nan
    total_profit = sales_df["gross_profit"].sum() if "gross_profit" in sales_df.columns else np.nan
    total_discount = sales_df["discount_amount"].sum() if "discount_amount" in sales_df.columns else np.nan

    gross_margin_pct = (
        total_profit / total_revenue
        if pd.notna(total_profit) and pd.notna(total_revenue) and total_revenue != 0
        else np.nan
    )

    discount_pct = (
        total_discount / total_revenue
        if pd.notna(total_discount) and pd.notna(total_revenue) and total_revenue != 0
        else np.nan
    )

    return pd.DataFrame([{
        "total_revenue": total_revenue,
        "total_gross_profit": total_profit,
        "gross_margin_pct": gross_margin_pct,
        "total_discount_amount": total_discount,
        "discount_pct_of_revenue": discount_pct,
    }])


def margin_by_group(
    sales_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """
    Margin and discount performance by category, branch, sku, or brand.
    """
    if sales_df is None or sales_df.empty or group_col not in sales_df.columns:
        return pd.DataFrame()

    agg_map = {}
    if "net_sales" in sales_df.columns:
        agg_map["net_sales"] = "sum"
    if "gross_profit" in sales_df.columns:
        agg_map["gross_profit"] = "sum"
    if "discount_amount" in sales_df.columns:
        agg_map["discount_amount"] = "sum"
    if "quantity" in sales_df.columns:
        agg_map["quantity"] = "sum"

    grouped = (
        sales_df
        .groupby(group_col, dropna=False)
        .agg(agg_map)
        .reset_index()
        .rename(columns={
            "net_sales": "total_revenue",
            "gross_profit": "total_gross_profit",
            "discount_amount": "total_discount_amount",
            "quantity": "total_units",
        })
    )

    if {"total_gross_profit", "total_revenue"}.issubset(grouped.columns):
        grouped["gross_margin_pct"] = np.where(
            grouped["total_revenue"].fillna(0) != 0,
            grouped["total_gross_profit"] / grouped["total_revenue"],
            np.nan,
        )

    if {"total_discount_amount", "total_revenue"}.issubset(grouped.columns):
        grouped["discount_pct_of_revenue"] = np.where(
            grouped["total_revenue"].fillna(0) != 0,
            grouped["total_discount_amount"] / grouped["total_revenue"],
            np.nan,
        )

    if "total_revenue" in grouped.columns:
        grouped = grouped.sort_values("total_revenue", ascending=False)

    return grouped


def identify_revenue_rich_profit_poor_items(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Flag items with strong revenue but weak margin.
    """
    if sales_df is None or sales_df.empty or "sku" not in sales_df.columns:
        return pd.DataFrame()

    item_perf = margin_by_group(sales_df, "sku")

    if item_perf.empty or "gross_margin_pct" not in item_perf.columns or "total_revenue" not in item_perf.columns:
        return item_perf

    revenue_threshold = item_perf["total_revenue"].quantile(0.75)
    low_margin_pct = BUSINESS_THRESHOLDS["margin"]["low_margin_pct"]

    item_perf["revenue_rich_profit_poor_flag"] = (
        (item_perf["total_revenue"] >= revenue_threshold) &
        (item_perf["gross_margin_pct"].fillna(0) < low_margin_pct)
    )

    return item_perf.sort_values(
        ["revenue_rich_profit_poor_flag", "total_revenue"],
        ascending=[False, False],
    )


def discount_pressure_items(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Identify SKUs where discount dependence may be hurting margin quality.
    """
    if sales_df is None or sales_df.empty or "sku" not in sales_df.columns:
        return pd.DataFrame()

    item_perf = margin_by_group(sales_df, "sku")

    if item_perf.empty or "discount_pct_of_revenue" not in item_perf.columns:
        return item_perf

    high_discount_pct = BUSINESS_THRESHOLDS["margin"]["high_discount_pct"]
    low_margin_pct = BUSINESS_THRESHOLDS["margin"]["low_margin_pct"]

    item_perf["discount_pressure_flag"] = (
        (item_perf["discount_pct_of_revenue"].fillna(0) >= high_discount_pct) &
        (item_perf["gross_margin_pct"].fillna(0) < low_margin_pct)
    )

    return item_perf.sort_values(
        ["discount_pressure_flag", "total_discount_amount"],
        ascending=[False, False],
    )