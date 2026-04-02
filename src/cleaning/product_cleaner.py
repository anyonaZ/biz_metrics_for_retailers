# src/cleaning/product_cleaner.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.schema_definitions import NUMERIC_COLUMNS


PRODUCT_NUMERIC_COLUMNS = NUMERIC_COLUMNS.get("products", [])


def coerce_product_numeric(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for col in PRODUCT_NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def standardize_product_text(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    text_cols = [
        "sku",
        "barcode",
        "product_name",
        "category",
        "subcategory",
        "department",
        "brand",
        "supplier_id",
        "unit_of_measure",
    ]

    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    if "product_name" in df.columns:
        df["product_name"] = df["product_name"].str.title()

    for col in ["category", "subcategory", "department", "brand", "unit_of_measure"]:
        if col in df.columns:
            df[col] = df[col].str.title()

    return df


def remove_product_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "sku" in df.columns:
        df = df.sort_values(by=["sku"]).drop_duplicates(subset=["sku"], keep="first")
    else:
        df = df.drop_duplicates()

    return df


def fill_product_defaults(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "active_flag" in df.columns:
        df["active_flag"] = df["active_flag"].fillna(True)
    else:
        df["active_flag"] = True

    for col in ["category", "subcategory", "department", "brand"]:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown")

    return df


def flag_product_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["flag_missing_sku"] = df["sku"].isna() if "sku" in df.columns else False
    df["flag_missing_product_name"] = df["product_name"].isna() if "product_name" in df.columns else False
    df["flag_missing_category"] = df["category"].isna() if "category" in df.columns else False

    if "standard_price" in df.columns:
        df["flag_missing_standard_price"] = df["standard_price"].isna()
    else:
        df["flag_missing_standard_price"] = True

    if "standard_cost" in df.columns:
        df["flag_missing_standard_cost"] = df["standard_cost"].isna()
    else:
        df["flag_missing_standard_cost"] = True

    return df


def clean_product_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df = coerce_product_numeric(df)
    df = standardize_product_text(df)
    df = remove_product_duplicates(df)
    df = fill_product_defaults(df)
    df = flag_product_quality_issues(df)

    return df