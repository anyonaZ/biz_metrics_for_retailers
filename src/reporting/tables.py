# src/reporting/tables.py


from __future__ import annotations

import pandas as pd
import numpy as np


def top_n_table(
    df: pd.DataFrame,
    sort_col: str,
    n: int = 10,
    ascending: bool = False,
) -> pd.DataFrame:
    """
    Return top N rows sorted by a given column.
    """
    if df is None or df.empty or sort_col not in df.columns:
        return pd.DataFrame()

    return df.sort_values(sort_col, ascending=ascending).head(n).copy()


def keep_preferred_columns(df: pd.DataFrame, preferred_columns: list[str]) -> pd.DataFrame:
    """
    Keep only columns that exist and are most useful for client-facing tables.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    cols = [col for col in preferred_columns if col in df.columns]
    return df[cols].copy() if cols else df.copy()


def build_kpi_snapshot_table(
    sales_overview_df: pd.DataFrame,
    margin_overview_df: pd.DataFrame,
    inventory_overview_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build a one-row KPI snapshot for the executive report.
    """
    row = {}

    if sales_overview_df is not None and not sales_overview_df.empty:
        s = sales_overview_df.iloc[0]
        row["transaction_count"] = s.get("transaction_count", np.nan)
        row["total_units_sold"] = s.get("total_units_sold", np.nan)
        row["total_revenue"] = s.get("total_revenue", np.nan)
        row["avg_basket_value"] = s.get("avg_basket_value", np.nan)
        row["avg_basket_items"] = s.get("avg_basket_items", np.nan)

    if margin_overview_df is not None and not margin_overview_df.empty:
        m = margin_overview_df.iloc[0]
        row["total_gross_profit"] = m.get("total_gross_profit", np.nan)
        row["gross_margin_pct"] = m.get("gross_margin_pct", np.nan)
        row["total_discount_amount"] = m.get("total_discount_amount", np.nan)
        row["discount_pct_of_revenue"] = m.get("discount_pct_of_revenue", np.nan)

    if inventory_overview_df is not None and not inventory_overview_df.empty:
        i = inventory_overview_df.iloc[0]
        row["sku_count"] = i.get("sku_count", np.nan)
        row["total_closing_qty"] = i.get("total_closing_qty", np.nan)
        row["total_stock_value_cost"] = i.get("total_stock_value_cost", np.nan)
        row["total_stock_value_retail"] = i.get("total_stock_value_retail", np.nan)

    return pd.DataFrame([row])


def build_top_issue_tables(
    dead_slow_stock_df: pd.DataFrame,
    cashier_risk_df: pd.DataFrame,
    pricing_by_branch_df: pd.DataFrame,
    shrinkage_by_branch_df: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """
    Build the key issue tables used in the client report.
    Curate columns so the PDF stays readable.
    """
    outputs = {}

    if dead_slow_stock_df is not None and not dead_slow_stock_df.empty:
        if "is_dead_stock" in dead_slow_stock_df.columns:
            dead_only = dead_slow_stock_df[dead_slow_stock_df["is_dead_stock"] == True].copy()
        else:
            dead_only = pd.DataFrame()

        dead_only = top_n_table(
            dead_only,
            sort_col="stock_value_cost" if "stock_value_cost" in dead_only.columns else "",
            n=10,
            ascending=False,
        )
        dead_only = keep_preferred_columns(
            dead_only,
            [
                "sku",
                "product_name",
                "category",
                "closing_qty",
                "stock_value_cost",
                "days_since_last_sale",
            ],
        )
        outputs["top_dead_stock"] = dead_only

        if "is_slow_moving" in dead_slow_stock_df.columns:
            slow_only = dead_slow_stock_df[dead_slow_stock_df["is_slow_moving"] == True].copy()
        else:
            slow_only = pd.DataFrame()

        slow_only = top_n_table(
            slow_only,
            sort_col="stock_value_cost" if "stock_value_cost" in slow_only.columns else "",
            n=10,
            ascending=False,
        )
        slow_only = keep_preferred_columns(
            slow_only,
            [
                "sku",
                "product_name",
                "category",
                "closing_qty",
                "stock_value_cost",
                "days_since_last_sale",
            ],
        )
        outputs["top_slow_stock"] = slow_only

    if cashier_risk_df is not None and not cashier_risk_df.empty:
        cashier_table = top_n_table(
            cashier_risk_df,
            sort_col="cashier_risk_score" if "cashier_risk_score" in cashier_risk_df.columns else "",
            n=10,
            ascending=False,
        )
        cashier_table = keep_preferred_columns(
            cashier_table,
            [
                "cashier_id",
                "transaction_count",
                "total_revenue",
                "discount_rate",
                "void_rate",
                "refund_rate",
                "cashier_risk_score",
                "cashier_risk_label",
            ],
        )
        outputs["top_cashier_risks"] = cashier_table

    if pricing_by_branch_df is not None and not pricing_by_branch_df.empty:
        pricing_table = top_n_table(
            pricing_by_branch_df,
            sort_col="pricing_risk_score" if "pricing_risk_score" in pricing_by_branch_df.columns else "",
            n=10,
            ascending=False,
        )
        pricing_table = keep_preferred_columns(
            pricing_table,
            [
                "branch_id",
                "avg_price_variance_pct",
                "transaction_count",
                "warning_count",
                "critical_count",
                "pricing_risk_score",
            ],
        )
        outputs["top_pricing_risks"] = pricing_table

    if shrinkage_by_branch_df is not None and not shrinkage_by_branch_df.empty:
        shrink_table = top_n_table(
            shrinkage_by_branch_df,
            sort_col="damage_expiry_value_est" if "damage_expiry_value_est" in shrinkage_by_branch_df.columns else "",
            n=10,
            ascending=False,
        )
        shrink_table = keep_preferred_columns(
            shrink_table,
            [
                "branch_id",
                "damage_expiry_qty",
                "damage_expiry_value_est",
                "adjustment_abs_qty",
                "damage_expiry_rate_vs_stock",
                "shrinkage_severity",
            ],
        )
        outputs["top_shrinkage_branches"] = shrink_table

    return outputs


def build_score_summary_table(scorecard_df: pd.DataFrame) -> pd.DataFrame:
    """
    Keep only the dimension-level score rows for report display.
    """
    if scorecard_df is None or scorecard_df.empty:
        return pd.DataFrame()

    keep_cols = [c for c in ["dimension", "weight", "score", "label"] if c in scorecard_df.columns]
    return scorecard_df[keep_cols].copy()