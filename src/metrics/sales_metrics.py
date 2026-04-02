# src/metrics/sales_metrics.py

from __future__ import annotations

import pandas as pd
import numpy as np


def compute_sales_overview(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    High-level sales overview KPIs.
    """
    if sales_df is None or sales_df.empty:
        return pd.DataFrame()

    transaction_count = (
        sales_df["transaction_id"].nunique()
        if "transaction_id" in sales_df.columns
        else np.nan
    )

    total_units = sales_df["quantity"].sum() if "quantity" in sales_df.columns else np.nan
    total_revenue = sales_df["net_sales"].sum() if "net_sales" in sales_df.columns else np.nan
    gross_profit = sales_df["gross_profit"].sum() if "gross_profit" in sales_df.columns else np.nan

    avg_basket_value = (
        total_revenue / transaction_count
        if pd.notna(total_revenue) and pd.notna(transaction_count) and transaction_count != 0
        else np.nan
    )

    avg_basket_items = (
        total_units / transaction_count
        if pd.notna(total_units) and pd.notna(transaction_count) and transaction_count != 0
        else np.nan
    )

    gross_margin_pct = (
        gross_profit / total_revenue
        if pd.notna(gross_profit) and pd.notna(total_revenue) and total_revenue != 0
        else np.nan
    )

    return pd.DataFrame(
        [{
            "transaction_count": transaction_count,
            "total_units_sold": total_units,
            "total_revenue": total_revenue,
            "total_gross_profit": gross_profit,
            "avg_basket_value": avg_basket_value,
            "avg_basket_items": avg_basket_items,
            "gross_margin_pct": gross_margin_pct,
        }]
    )


def sales_by_group(
    sales_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """
    Aggregate sales by a grouping column such as category, branch_id, sku, or brand.
    """
    if sales_df is None or sales_df.empty or group_col not in sales_df.columns:
        return pd.DataFrame()

    agg_map = {}
    if "transaction_id" in sales_df.columns:
        agg_map["transaction_id"] = "nunique"
    if "quantity" in sales_df.columns:
        agg_map["quantity"] = "sum"
    if "net_sales" in sales_df.columns:
        agg_map["net_sales"] = "sum"
    if "gross_profit" in sales_df.columns:
        agg_map["gross_profit"] = "sum"

    grouped = (
        sales_df
        .groupby(group_col, dropna=False)
        .agg(agg_map)
        .reset_index()
    )

    rename_map = {
        "transaction_id": "transaction_count",
        "quantity": "total_units",
        "net_sales": "total_revenue",
        "gross_profit": "total_gross_profit",
    }
    grouped = grouped.rename(columns=rename_map)

    if {"total_gross_profit", "total_revenue"}.issubset(grouped.columns):
        grouped["gross_margin_pct"] = np.where(
            grouped["total_revenue"].fillna(0) != 0,
            grouped["total_gross_profit"] / grouped["total_revenue"],
            np.nan,
        )

    if "total_revenue" in grouped.columns:
        grouped = grouped.sort_values("total_revenue", ascending=False)

    return grouped


def monthly_sales_trend(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Monthly revenue and profit trend.
    """
    if sales_df is None or sales_df.empty or "year_month" not in sales_df.columns:
        return pd.DataFrame()

    agg_map = {}
    if "transaction_id" in sales_df.columns:
        agg_map["transaction_id"] = "nunique"
    if "quantity" in sales_df.columns:
        agg_map["quantity"] = "sum"
    if "net_sales" in sales_df.columns:
        agg_map["net_sales"] = "sum"
    if "gross_profit" in sales_df.columns:
        agg_map["gross_profit"] = "sum"

    trend = (
        sales_df
        .groupby("year_month", dropna=False)
        .agg(agg_map)
        .reset_index()
        .sort_values("year_month")
    )

    trend = trend.rename(columns={
        "transaction_id": "transaction_count",
        "quantity": "total_units",
        "net_sales": "total_revenue",
        "gross_profit": "total_gross_profit",
    })

    if {"total_gross_profit", "total_revenue"}.issubset(trend.columns):
        trend["gross_margin_pct"] = np.where(
            trend["total_revenue"].fillna(0) != 0,
            trend["total_gross_profit"] / trend["total_revenue"],
            np.nan,
        )

    if "total_revenue" in trend.columns:
        trend["revenue_growth_pct"] = trend["total_revenue"].pct_change()

    return trend


def basket_metrics(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Basket-level transaction metrics.
    """
    if sales_df is None or sales_df.empty or "transaction_id" not in sales_df.columns:
        return pd.DataFrame()

    agg_map = {}
    if "quantity" in sales_df.columns:
        agg_map["quantity"] = "sum"
    if "net_sales" in sales_df.columns:
        agg_map["net_sales"] = "sum"
    if "gross_profit" in sales_df.columns:
        agg_map["gross_profit"] = "sum"
    if "sku" in sales_df.columns:
        agg_map["sku"] = "nunique"

    basket_df = (
        sales_df
        .groupby("transaction_id", dropna=False)
        .agg(agg_map)
        .reset_index()
        .rename(columns={
            "quantity": "basket_units",
            "net_sales": "basket_value",
            "gross_profit": "basket_gross_profit",
            "sku": "distinct_skus",
        })
    )

    return basket_df