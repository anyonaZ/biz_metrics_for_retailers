# src/recommendations/engine.py

from __future__ import annotations

import pandas as pd
import numpy as np


def recommend_from_dead_stock(dead_slow_stock_df: pd.DataFrame) -> pd.DataFrame:
    if dead_slow_stock_df is None or dead_slow_stock_df.empty:
        return pd.DataFrame()

    if "is_dead_stock" not in dead_slow_stock_df.columns:
        return pd.DataFrame()

    dead_df = dead_slow_stock_df[dead_slow_stock_df["is_dead_stock"]].copy()
    if dead_df.empty:
        return pd.DataFrame()

    trapped_value = dead_df["stock_value_cost"].sum() if "stock_value_cost" in dead_df.columns else np.nan
    dead_count = len(dead_df)

    return pd.DataFrame([{
        "issue_type": "dead_stock",
        "severity_driver": trapped_value,
        "headline": f"{dead_count} SKUs classified as dead stock",
        "recommendation": "Freeze reorders for dead stock SKUs, run clearance offers, and review assortment decisions.",
        "estimated_impact_context": f"Estimated trapped cost value: {trapped_value:.2f}" if pd.notna(trapped_value) else "Trapped value estimate unavailable",
    }])


def recommend_from_slow_stock(dead_slow_stock_df: pd.DataFrame) -> pd.DataFrame:
    if dead_slow_stock_df is None or dead_slow_stock_df.empty or "is_slow_moving" not in dead_slow_stock_df.columns:
        return pd.DataFrame()

    slow_df = dead_slow_stock_df[dead_slow_stock_df["is_slow_moving"]].copy()
    if slow_df.empty:
        return pd.DataFrame()

    slow_count = len(slow_df)
    stock_value = slow_df["stock_value_cost"].sum() if "stock_value_cost" in slow_df.columns else np.nan

    return pd.DataFrame([{
        "issue_type": "slow_stock",
        "severity_driver": stock_value,
        "headline": f"{slow_count} SKUs flagged as slow moving",
        "recommendation": "Reduce reorder frequency, bundle weak movers with strong items, and review category shelf allocation.",
        "estimated_impact_context": f"Slow-moving stock value at cost: {stock_value:.2f}" if pd.notna(stock_value) else "Slow-moving value estimate unavailable",
    }])


def recommend_from_cashier_risk(cashier_risk_df: pd.DataFrame) -> pd.DataFrame:
    if cashier_risk_df is None or cashier_risk_df.empty or "cashier_risk_label" not in cashier_risk_df.columns:
        return pd.DataFrame()

    risky = cashier_risk_df[cashier_risk_df["cashier_risk_label"].isin(["critical", "warning"])].copy()
    if risky.empty:
        return pd.DataFrame()

    risky_count = len(risky)

    return pd.DataFrame([{
        "issue_type": "cashier_risk",
        "severity_driver": risky["cashier_risk_score"].sum() if "cashier_risk_score" in risky.columns else risky_count,
        "headline": f"{risky_count} cashiers on warning or critical risk status",
        "recommendation": "Audit refund, void, and discount approval behavior for flagged cashiers and tighten control workflows.",
        "estimated_impact_context": "Cashier-level anomaly patterns require review.",
    }])


def recommend_from_pricing_risk(pricing_by_branch_df: pd.DataFrame) -> pd.DataFrame:
    if pricing_by_branch_df is None or pricing_by_branch_df.empty or "pricing_risk_score" not in pricing_by_branch_df.columns:
        return pd.DataFrame()

    high_risk = pricing_by_branch_df[pricing_by_branch_df["pricing_risk_score"].fillna(0) > 0].copy()
    if high_risk.empty:
        return pd.DataFrame()

    return pd.DataFrame([{
        "issue_type": "pricing_risk",
        "severity_driver": high_risk["pricing_risk_score"].sum(),
        "headline": f"{len(high_risk)} branches show pricing variance pressure",
        "recommendation": "Review price execution, investigate underpricing, and strengthen discount authorization controls.",
        "estimated_impact_context": "Pricing inconsistencies may be eroding margin.",
    }])


def recommend_from_shrinkage(shrinkage_by_branch_df: pd.DataFrame) -> pd.DataFrame:
    if shrinkage_by_branch_df is None or shrinkage_by_branch_df.empty or "shrinkage_severity" not in shrinkage_by_branch_df.columns:
        return pd.DataFrame()

    risky = shrinkage_by_branch_df[shrinkage_by_branch_df["shrinkage_severity"].isin(["critical", "warning"])].copy()
    if risky.empty:
        return pd.DataFrame()

    impact = risky["damage_expiry_value_est"].sum() if "damage_expiry_value_est" in risky.columns else np.nan

    return pd.DataFrame([{
        "issue_type": "shrinkage_risk",
        "severity_driver": impact if pd.notna(impact) else len(risky),
        "headline": f"{len(risky)} branches show shrinkage warning or critical signals",
        "recommendation": "Investigate stock handling, expiry management, receiving controls, and loss-prevention processes in flagged branches.",
        "estimated_impact_context": f"Estimated damage/expiry value: {impact:.2f}" if pd.notna(impact) else "Damage/expiry value estimate unavailable",
    }])


def build_recommendations(
    dead_slow_stock_df: pd.DataFrame,
    cashier_risk_df: pd.DataFrame,
    pricing_by_branch_df: pd.DataFrame,
    shrinkage_by_branch_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build a combined recommendation set.
    """
    recs = [
        recommend_from_dead_stock(dead_slow_stock_df),
        recommend_from_slow_stock(dead_slow_stock_df),
        recommend_from_cashier_risk(cashier_risk_df),
        recommend_from_pricing_risk(pricing_by_branch_df),
        recommend_from_shrinkage(shrinkage_by_branch_df),
    ]

    recs = [r for r in recs if r is not None and not r.empty]

    if not recs:
        return pd.DataFrame()

    return pd.concat(recs, ignore_index=True)