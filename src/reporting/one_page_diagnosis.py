# src/reporting/one_page_diagnosis.py


from __future__ import annotations

import pandas as pd
import numpy as np


def build_one_page_diagnosis(
    executive_summary_df: pd.DataFrame,
    scorecard_df: pd.DataFrame,
    prioritized_recommendations_df: pd.DataFrame,
    kpi_snapshot_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build a one-row, one-page diagnosis summary table.
    """
    row = {
        "overall_score": np.nan,
        "overall_label": None,
        "strongest_dimension": None,
        "weakest_dimension": None,
        "top_priority_issue": None,
        "top_priority_action": None,
        "total_revenue": np.nan,
        "total_gross_profit": np.nan,
        "gross_margin_pct": np.nan,
        "total_stock_value_cost": np.nan,
        "avg_basket_value": np.nan,
    }

    if executive_summary_df is not None and not executive_summary_df.empty:
        ex = executive_summary_df.iloc[0]
        row["overall_score"] = ex.get("overall_score", np.nan)
        row["overall_label"] = ex.get("overall_label", None)
        row["top_priority_issue"] = ex.get("top_priority_issue", None)
        row["top_priority_action"] = ex.get("top_priority_recommendation", None)

    if scorecard_df is not None and not scorecard_df.empty and {"dimension", "score"}.issubset(scorecard_df.columns):
        score_only = scorecard_df[["dimension", "score"]].dropna()
        if not score_only.empty:
            row["strongest_dimension"] = score_only.sort_values("score", ascending=False)["dimension"].iloc[0]
            row["weakest_dimension"] = score_only.sort_values("score", ascending=True)["dimension"].iloc[0]

    if kpi_snapshot_df is not None and not kpi_snapshot_df.empty:
        kpi = kpi_snapshot_df.iloc[0]
        row["total_revenue"] = kpi.get("total_revenue", np.nan)
        row["total_gross_profit"] = kpi.get("total_gross_profit", np.nan)
        row["gross_margin_pct"] = kpi.get("gross_margin_pct", np.nan)
        row["total_stock_value_cost"] = kpi.get("total_stock_value_cost", np.nan)
        row["avg_basket_value"] = kpi.get("avg_basket_value", np.nan)

    return pd.DataFrame([row])


def build_one_page_diagnosis_narrative(one_page_df: pd.DataFrame) -> str:
    """
    Build a concise, client-facing diagnosis paragraph.
    """
    if one_page_df is None or one_page_df.empty:
        return "One-page diagnosis unavailable."

    row = one_page_df.iloc[0]

    overall_label = row.get("overall_label", "unknown")
    overall_score = row.get("overall_score", np.nan)
    strongest = row.get("strongest_dimension", "not identified")
    weakest = row.get("weakest_dimension", "not identified")
    issue = row.get("top_priority_issue", "No major issue identified.")
    action = row.get("top_priority_action", "No action recommendation available.")

    score_text = f"{overall_score:.2f}" if pd.notna(overall_score) else "N/A"

    return (
        f"The business is currently assessed as '{overall_label}' with a health score of {score_text}. "
        f"The strongest dimension is {strongest}, while the weakest dimension is {weakest}. "
        f"The top issue requiring management attention is: {issue}. "
        f"Recommended immediate action: {action}"
    )