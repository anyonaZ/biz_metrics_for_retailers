# src/metrics/inventory_metrics.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.business_thresholds import BUSINESS_THRESHOLDS, CATEGORY_THRESHOLD_OVERRIDES


def inventory_overview(inventory_df: pd.DataFrame) -> pd.DataFrame:
    """
    High-level inventory KPIs.
    """
    if inventory_df is None or inventory_df.empty:
        return pd.DataFrame()

    closing_qty = inventory_df["closing_qty"].sum() if "closing_qty" in inventory_df.columns else np.nan
    stock_value_cost = inventory_df["stock_value_cost"].sum() if "stock_value_cost" in inventory_df.columns else np.nan
    stock_value_retail = inventory_df["stock_value_retail"].sum() if "stock_value_retail" in inventory_df.columns else np.nan
    sku_count = inventory_df["sku"].nunique() if "sku" in inventory_df.columns else np.nan

    return pd.DataFrame([{
        "sku_count": sku_count,
        "total_closing_qty": closing_qty,
        "total_stock_value_cost": stock_value_cost,
        "total_stock_value_retail": stock_value_retail,
    }])


def compute_stock_cover_days(
    inventory_df: pd.DataFrame,
    sales_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Estimate stock cover days using current stock divided by average daily units sold.
    """
    if (
        inventory_df is None or inventory_df.empty or
        sales_df is None or sales_df.empty or
        "sku" not in inventory_df.columns or
        "sku" not in sales_df.columns
    ):
        return pd.DataFrame()

    stock = (
        inventory_df.groupby("sku", dropna=False)["closing_qty"]
        .sum()
        .reset_index()
        .rename(columns={"closing_qty": "closing_qty"})
    )

    if "transaction_date" not in sales_df.columns or "quantity" not in sales_df.columns:
        return stock.assign(avg_daily_units=np.nan, stock_cover_days=np.nan)

    sales_daily = (
        sales_df.groupby(["sku", "transaction_date"], dropna=False)["quantity"]
        .sum()
        .reset_index()
    )

    avg_daily = (
        sales_daily.groupby("sku", dropna=False)["quantity"]
        .mean()
        .reset_index()
        .rename(columns={"quantity": "avg_daily_units"})
    )

    merged = stock.merge(avg_daily, on="sku", how="left")

    merged["stock_cover_days"] = np.where(
        merged["avg_daily_units"].fillna(0) > 0,
        merged["closing_qty"] / merged["avg_daily_units"],
        np.nan,
    )

    return merged


def identify_dead_and_slow_stock(
    inventory_df: pd.DataFrame,
    sales_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Flag SKUs as dead stock or slow moving based on days since last sale
    and current stock on hand.
    """
    if (
        inventory_df is None or inventory_df.empty or
        "sku" not in inventory_df.columns or
        "closing_qty" not in inventory_df.columns
    ):
        return pd.DataFrame()

    base = inventory_df.copy()

    latest_stock = (
        base.sort_values("snapshot_date")
        .groupby("sku", dropna=False)
        .tail(1)
        .copy()
    ) if "snapshot_date" in base.columns else base.copy()

    latest_stock = latest_stock[[
        col for col in [
            "sku", "product_name", "category", "subcategory", "department",
            "brand", "closing_qty", "stock_value_cost", "stock_value_retail", "snapshot_date"
        ] if col in latest_stock.columns
    ]].copy()

    if sales_df is not None and not sales_df.empty and {"sku", "transaction_date"}.issubset(sales_df.columns):
        last_sale = (
            sales_df.groupby("sku", dropna=False)["transaction_date"]
            .max()
            .reset_index()
            .rename(columns={"transaction_date": "last_sale_date"})
        )
        latest_stock = latest_stock.merge(last_sale, on="sku", how="left")
    else:
        latest_stock["last_sale_date"] = pd.NaT

    reference_date = None
    if "snapshot_date" in latest_stock.columns and latest_stock["snapshot_date"].notna().any():
        reference_date = latest_stock["snapshot_date"].max()
    elif "last_sale_date" in latest_stock.columns and latest_stock["last_sale_date"].notna().any():
        reference_date = latest_stock["last_sale_date"].max()
    else:
        reference_date = pd.Timestamp.today().normalize()

    latest_stock["days_since_last_sale"] = (
        reference_date - latest_stock["last_sale_date"]
    ).dt.days

    default_dead_days = BUSINESS_THRESHOLDS["inventory"]["dead_stock_days_default"]
    default_slow_days = BUSINESS_THRESHOLDS["inventory"]["slow_moving_days_default"]

    def category_dead_days(category):
        if pd.isna(category):
            return default_dead_days
        return CATEGORY_THRESHOLD_OVERRIDES.get(category, {}).get("dead_stock_days_default", default_dead_days)

    def category_slow_days(category):
        if pd.isna(category):
            return default_slow_days
        return CATEGORY_THRESHOLD_OVERRIDES.get(category, {}).get("slow_moving_days_default", default_slow_days)

    latest_stock["dead_stock_days_threshold"] = (
        latest_stock["category"].apply(category_dead_days)
        if "category" in latest_stock.columns else default_dead_days
    )
    latest_stock["slow_stock_days_threshold"] = (
        latest_stock["category"].apply(category_slow_days)
        if "category" in latest_stock.columns else default_slow_days
    )

    latest_stock["is_dead_stock"] = (
        latest_stock["closing_qty"].fillna(0) > 0
    ) & (
        latest_stock["days_since_last_sale"].fillna(-1) >= latest_stock["dead_stock_days_threshold"]
    )

    latest_stock["is_slow_moving"] = (
        latest_stock["closing_qty"].fillna(0) > 0
    ) & (
        latest_stock["days_since_last_sale"].fillna(-1) >= latest_stock["slow_stock_days_threshold"]
    ) & (~latest_stock["is_dead_stock"])

    return latest_stock.sort_values(
        ["is_dead_stock", "is_slow_moving", "days_since_last_sale"],
        ascending=[False, False, False],
    )


def inventory_turnover_by_sku(
    inventory_df: pd.DataFrame,
    sales_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Estimate inventory turnover using COGS / average stock value at cost.
    """
    if (
        inventory_df is None or inventory_df.empty or
        sales_df is None or sales_df.empty or
        "sku" not in inventory_df.columns or
        "sku" not in sales_df.columns
    ):
        return pd.DataFrame()

    if "stock_value_cost" not in inventory_df.columns:
        return pd.DataFrame()

    avg_stock = (
        inventory_df.groupby("sku", dropna=False)["stock_value_cost"]
        .mean()
        .reset_index()
        .rename(columns={"stock_value_cost": "avg_stock_value_cost"})
    )

    cogs_col = "cost_of_goods_sold" if "cost_of_goods_sold" in sales_df.columns else None
    if cogs_col is None:
        return avg_stock.assign(total_cogs=np.nan, inventory_turnover=np.nan)

    cogs = (
        sales_df.groupby("sku", dropna=False)[cogs_col]
        .sum()
        .reset_index()
        .rename(columns={cogs_col: "total_cogs"})
    )

    merged = avg_stock.merge(cogs, on="sku", how="left")

    merged["inventory_turnover"] = np.where(
        merged["avg_stock_value_cost"].fillna(0) != 0,
        merged["total_cogs"] / merged["avg_stock_value_cost"],
        np.nan,
    )

    return merged