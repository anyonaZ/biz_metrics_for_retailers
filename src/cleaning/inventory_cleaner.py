# src/cleaning/inventory_cleaner.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.schema_definitions import NUMERIC_COLUMNS


INVENTORY_NUMERIC_COLUMNS = NUMERIC_COLUMNS.get("inventory", [])


def parse_inventory_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse inventory snapshot date using day-first interpretation
    so dates align with dd/mm/yyyy style where applicable.
    """
    df = df.copy()

    if "snapshot_date" in df.columns:
        df["snapshot_date"] = pd.to_datetime(
            df["snapshot_date"],
            errors="coerce",
            dayfirst=True,
        )

    return df


def coerce_inventory_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert expected inventory numeric columns to numeric dtype.
    Invalid values become NaN.
    """
    df = df.copy()

    for col in INVENTORY_NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def standardize_inventory_text(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize common inventory text columns.
    """
    df = df.copy()

    text_cols = ["sku", "branch_id"]

    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    return df


def remove_inventory_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate inventory snapshots using the strongest available keys.
    """
    df = df.copy()

    dedupe_keys = [
        col for col in ["snapshot_date", "branch_id", "sku"]
        if col in df.columns
    ]

    if dedupe_keys:
        df = df.drop_duplicates(subset=dedupe_keys, keep="last")
    else:
        df = df.drop_duplicates()

    return df


def normalize_inventory_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean impossible numeric values and flag negative stock.
    """
    df = df.copy()

    qty_cols = [
        "opening_qty",
        "received_qty",
        "sold_qty",
        "returned_qty",
        "adjusted_qty",
        "damaged_qty",
        "expired_qty",
        "closing_qty",
    ]

    for col in qty_cols:
        if col in df.columns:
            df[col] = df[col].replace([np.inf, -np.inf], np.nan)

    if "closing_qty" in df.columns:
        df["flag_negative_closing_qty"] = df["closing_qty"].fillna(0) < 0
    else:
        df["flag_negative_closing_qty"] = False

    return df


def derive_inventory_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create derived inventory fields for reporting and later analytics.
    """
    df = df.copy()

    if "stock_value_cost" in df.columns and "closing_qty" in df.columns:
        df["avg_unit_cost_est"] = np.where(
            df["closing_qty"].fillna(0) != 0,
            df["stock_value_cost"] / df["closing_qty"],
            np.nan,
        )

    if "snapshot_date" in df.columns:
        df["year"] = df["snapshot_date"].dt.year
        df["month"] = df["snapshot_date"].dt.month
        df["year_month"] = df["snapshot_date"].dt.to_period("M").astype(str)
        df["snapshot_date_display"] = df["snapshot_date"].dt.strftime("%d/%m/%Y")

    return df


def flag_inventory_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add row-level inventory quality flags.
    """
    df = df.copy()

    df["flag_missing_sku"] = df["sku"].isna() if "sku" in df.columns else False
    df["flag_missing_snapshot_date"] = (
        df["snapshot_date"].isna() if "snapshot_date" in df.columns else False
    )
    df["flag_missing_closing_qty"] = (
        df["closing_qty"].isna() if "closing_qty" in df.columns else False
    )

    return df


def clean_inventory_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Full inventory cleaning pipeline.
    """
    df = df.copy()

    df = parse_inventory_dates(df)
    df = coerce_inventory_numeric(df)
    df = standardize_inventory_text(df)
    df = remove_inventory_duplicates(df)
    df = normalize_inventory_values(df)
    df = derive_inventory_fields(df)
    df = flag_inventory_quality_issues(df)

    return df