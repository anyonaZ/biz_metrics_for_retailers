# src/cleaning/harmonizer.py

from __future__ import annotations

import pandas as pd
import numpy as np


def harmonize_sales_with_products(
    sales_df: pd.DataFrame,
    products_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Enrich sales data using product master where columns are missing.
    Product master is treated as the stronger reference source for
    category, subcategory, department, brand, and standard cost/price.
    """
    sales_df = sales_df.copy()
    products_df = products_df.copy()

    product_cols_to_merge = [
        col for col in [
            "sku",
            "product_name",
            "category",
            "subcategory",
            "department",
            "brand",
            "supplier_id",
            "standard_cost",
            "standard_price",
        ]
        if col in products_df.columns
    ]

    if "sku" not in sales_df.columns or "sku" not in products_df.columns:
        return sales_df

    product_ref = products_df[product_cols_to_merge].drop_duplicates(subset=["sku"])

    merged = sales_df.merge(
        product_ref,
        on="sku",
        how="left",
        suffixes=("", "_product"),
    )

    fill_pairs = [
        ("product_name", "product_name_product"),
        ("category", "category_product"),
        ("subcategory", "subcategory_product"),
        ("department", "department_product"),
        ("brand", "brand_product"),
    ]

    for base_col, ref_col in fill_pairs:
        if base_col in merged.columns and ref_col in merged.columns:
            merged[base_col] = merged[base_col].fillna(merged[ref_col])
        elif ref_col in merged.columns:
            merged[base_col] = merged[ref_col]

    if "cost_of_goods_sold" not in merged.columns and {"quantity", "standard_cost"}.issubset(merged.columns):
        merged["cost_of_goods_sold"] = merged["quantity"] * merged["standard_cost"]

    if "gross_profit" not in merged.columns and {"net_sales", "cost_of_goods_sold"}.issubset(merged.columns):
        merged["gross_profit"] = merged["net_sales"] - merged["cost_of_goods_sold"]

    if "gross_margin_pct" not in merged.columns and {"gross_profit", "net_sales"}.issubset(merged.columns):
        merged["gross_margin_pct"] = np.where(
            merged["net_sales"].fillna(0) != 0,
            merged["gross_profit"] / merged["net_sales"],
            np.nan,
        )

    drop_cols = [col for col in merged.columns if col.endswith("_product")]
    merged = merged.drop(columns=drop_cols, errors="ignore")

    return merged


def harmonize_inventory_with_products(
    inventory_df: pd.DataFrame,
    products_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Enrich inventory data using product master.
    """
    inventory_df = inventory_df.copy()
    products_df = products_df.copy()

    product_cols_to_merge = [
        col for col in [
            "sku",
            "product_name",
            "category",
            "subcategory",
            "department",
            "brand",
            "supplier_id",
            "standard_cost",
            "standard_price",
        ]
        if col in products_df.columns
    ]

    if "sku" not in inventory_df.columns or "sku" not in products_df.columns:
        return inventory_df

    product_ref = products_df[product_cols_to_merge].drop_duplicates(subset=["sku"])

    merged = inventory_df.merge(
        product_ref,
        on="sku",
        how="left",
        suffixes=("", "_product"),
    )

    for base_col in ["product_name", "category", "subcategory", "department", "brand"]:
        ref_col = f"{base_col}_product"
        if base_col in merged.columns and ref_col in merged.columns:
            merged[base_col] = merged[base_col].fillna(merged[ref_col])
        elif ref_col in merged.columns:
            merged[base_col] = merged[ref_col]

    if "stock_value_cost" not in merged.columns and {"closing_qty", "standard_cost"}.issubset(merged.columns):
        merged["stock_value_cost"] = merged["closing_qty"] * merged["standard_cost"]

    if "stock_value_retail" not in merged.columns and {"closing_qty", "standard_price"}.issubset(merged.columns):
        merged["stock_value_retail"] = merged["closing_qty"] * merged["standard_price"]

    drop_cols = [col for col in merged.columns if col.endswith("_product")]
    merged = merged.drop(columns=drop_cols, errors="ignore")

    return merged


def build_cleaning_summary(
    original_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    dataset_name: str,
) -> pd.DataFrame:
    """
    Simple before-vs-after cleaning summary.
    """
    return pd.DataFrame(
        [
            {
                "dataset_name": dataset_name,
                "rows_before": len(original_df),
                "rows_after": len(cleaned_df),
                "columns_after": len(cleaned_df.columns),
                "duplicates_removed": max(len(original_df) - len(cleaned_df), 0),
            }
        ]
    )


def build_data_quality_summary(
    df: pd.DataFrame,
    dataset_name: str,
) -> pd.DataFrame:
    """
    Build a compact dataset-level data quality summary for downstream
    diagnostics, scoring, and reporting.
    """
    row_count = len(df)

    def safe_rate(series_name: str) -> float:
        if series_name in df.columns and row_count > 0:
            return float(df[series_name].fillna(False).mean())
        return 0.0

    def safe_count(series_name: str) -> int:
        if series_name in df.columns:
            return int(df[series_name].fillna(False).sum())
        return 0

    summary = {
        "dataset_name": dataset_name,
        "row_count": row_count,
        "missing_sku_count": safe_count("flag_missing_sku"),
        "missing_sku_rate": safe_rate("flag_missing_sku"),
        "missing_product_name_count": safe_count("flag_missing_product_name"),
        "missing_product_name_rate": safe_rate("flag_missing_product_name"),
        "missing_category_count": safe_count("flag_missing_category"),
        "missing_category_rate": safe_rate("flag_missing_category"),
        "missing_date_count": (
            safe_count("flag_missing_transaction_date")
            + safe_count("flag_missing_snapshot_date")
        ),
        "missing_date_rate": (
            safe_rate("flag_missing_transaction_date")
            + safe_rate("flag_missing_snapshot_date")
        ),
        "missing_closing_qty_count": safe_count("flag_missing_closing_qty"),
        "missing_closing_qty_rate": safe_rate("flag_missing_closing_qty"),
        "negative_stock_count": safe_count("flag_negative_closing_qty"),
        "negative_stock_rate": safe_rate("flag_negative_closing_qty"),
        "non_positive_sales_count": safe_count("flag_non_positive_sales"),
        "non_positive_sales_rate": safe_rate("flag_non_positive_sales"),
        "non_positive_quantity_count": safe_count("flag_non_positive_quantity"),
        "non_positive_quantity_rate": safe_rate("flag_non_positive_quantity"),
        "missing_standard_price_count": safe_count("flag_missing_standard_price"),
        "missing_standard_price_rate": safe_rate("flag_missing_standard_price"),
        "missing_standard_cost_count": safe_count("flag_missing_standard_cost"),
        "missing_standard_cost_rate": safe_rate("flag_missing_standard_cost"),
    }

    return pd.DataFrame([summary])