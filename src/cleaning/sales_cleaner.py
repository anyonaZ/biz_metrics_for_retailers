# src/cleaning/sales_cleaner.py

from __future__ import annotations

import pandas as pd
import numpy as np

from config.schema_definitions import NUMERIC_COLUMNS


SALES_NUMERIC_COLUMNS = NUMERIC_COLUMNS.get("sales", [])


def parse_sales_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse sales date column using day-first interpretation so dates
    are handled in dd/mm/yyyy style where applicable.
    """
    df = df.copy()

    if "transaction_date" in df.columns:
        df["transaction_date"] = pd.to_datetime(
            df["transaction_date"],
            errors="coerce",
            dayfirst=True,
        )

    return df


def coerce_sales_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert expected numeric sales columns to numeric dtype.
    Invalid values become NaN.
    """
    df = df.copy()

    for col in SALES_NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def standardize_sales_text(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardize common text columns.
    """
    df = df.copy()

    text_cols = [
        "transaction_id",
        "sku",
        "barcode",
        "product_name",
        "category",
        "subcategory",
        "department",
        "brand",
        "branch_id",
        "cashier_id",
        "payment_method",
    ]

    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    if "product_name" in df.columns:
        df["product_name"] = df["product_name"].str.title()

    if "category" in df.columns:
        df["category"] = df["category"].str.title()

    if "subcategory" in df.columns:
        df["subcategory"] = df["subcategory"].str.title()

    if "department" in df.columns:
        df["department"] = df["department"].str.title()

    if "brand" in df.columns:
        df["brand"] = df["brand"].str.title()

    if "payment_method" in df.columns:
        df["payment_method"] = df["payment_method"].str.title()

    return df


def normalize_sales_boolean_flags(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize boolean-like flag columns into clean integer 0/1 fields.
    This prevents downstream aggregation bugs in risk analysis.
    """
    df = df.copy()

    flag_columns = ["void_flag", "promo_flag"]

    truthy_values = {"true", "1", "yes", "y", "t"}
    falsy_values = {"false", "0", "no", "n", "f", "", "nan", "none"}

    for col in flag_columns:
        if col in df.columns:
            normalized = (
                df[col]
                .fillna(False)
                .astype(str)
                .str.strip()
                .str.lower()
            )

            df[col] = np.where(
                normalized.isin(truthy_values),
                1,
                np.where(normalized.isin(falsy_values), 0, 0),
            ).astype(int)

    return df


def remove_sales_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate sales rows using the most meaningful keys available.
    """
    df = df.copy()

    dedupe_keys = [
        col for col in ["transaction_id", "sku", "transaction_date"]
        if col in df.columns
    ]

    if dedupe_keys:
        df = df.drop_duplicates(subset=dedupe_keys)
    else:
        df = df.drop_duplicates()

    return df


def handle_sales_quantity_and_price_rules(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply basic sanity rules to quantity and unit price fields.
    """
    df = df.copy()

    if "quantity" in df.columns:
        df["quantity"] = df["quantity"].replace([np.inf, -np.inf], np.nan)

    if "unit_price" in df.columns:
        df["unit_price"] = df["unit_price"].replace([np.inf, -np.inf], np.nan)

    if "quantity" in df.columns:
        df.loc[df["quantity"] == 0, "quantity"] = np.nan

    if "unit_price" in df.columns:
        df.loc[df["unit_price"] < 0, "unit_price"] = np.nan

    return df


def derive_sales_financial_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create financial fields used later in metrics and scoring.
    """
    df = df.copy()

    if "gross_sales" not in df.columns and {"quantity", "unit_price"}.issubset(df.columns):
        df["gross_sales"] = df["quantity"] * df["unit_price"]

    if "discount_amount" not in df.columns:
        df["discount_amount"] = 0.0

    if "net_sales" not in df.columns and "gross_sales" in df.columns:
        df["net_sales"] = df["gross_sales"] - df["discount_amount"].fillna(0)

    if "gross_profit" not in df.columns and {"net_sales", "cost_of_goods_sold"}.issubset(df.columns):
        df["gross_profit"] = df["net_sales"] - df["cost_of_goods_sold"]

    if "gross_margin_pct" not in df.columns and {"gross_profit", "net_sales"}.issubset(df.columns):
        df["gross_margin_pct"] = np.where(
            df["net_sales"].fillna(0) != 0,
            df["gross_profit"] / df["net_sales"],
            np.nan,
        )

    if "discount_rate" not in df.columns and {"discount_amount", "gross_sales"}.issubset(df.columns):
        df["discount_rate"] = np.where(
            df["gross_sales"].fillna(0) != 0,
            df["discount_amount"] / df["gross_sales"],
            np.nan,
        )

    return df


def derive_sales_time_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive analysis-friendly time fields and a display-friendly date field.
    """
    df = df.copy()

    if "transaction_date" in df.columns:
        df["year"] = df["transaction_date"].dt.year
        df["month"] = df["transaction_date"].dt.month
        df["day"] = df["transaction_date"].dt.day
        df["day_name"] = df["transaction_date"].dt.day_name()
        df["year_month"] = df["transaction_date"].dt.to_period("M").astype(str)
        df["transaction_date_display"] = df["transaction_date"].dt.strftime("%d/%m/%Y")

    if "transaction_time" in df.columns:
        parsed_time = pd.to_datetime(df["transaction_time"], errors="coerce")
        df["transaction_hour"] = parsed_time.dt.hour

    return df


def flag_sales_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add row-level quality flags for later diagnostics.
    """
    df = df.copy()

    df["flag_missing_sku"] = df["sku"].isna() if "sku" in df.columns else False
    df["flag_missing_product_name"] = df["product_name"].isna() if "product_name" in df.columns else False
    df["flag_missing_transaction_date"] = (
        df["transaction_date"].isna() if "transaction_date" in df.columns else False
    )
    df["flag_non_positive_sales"] = (
        df["net_sales"].fillna(0) <= 0 if "net_sales" in df.columns else False
    )
    df["flag_non_positive_quantity"] = (
        df["quantity"].fillna(0) <= 0 if "quantity" in df.columns else False
    )

    return df


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Full sales cleaning pipeline.
    """
    df = df.copy()

    df = parse_sales_dates(df)
    df = coerce_sales_numeric(df)
    df = standardize_sales_text(df)
    df = normalize_sales_boolean_flags(df)
    df = remove_sales_duplicates(df)
    df = handle_sales_quantity_and_price_rules(df)
    df = derive_sales_financial_fields(df)
    df = derive_sales_time_fields(df)
    df = flag_sales_quality_issues(df)

    return df