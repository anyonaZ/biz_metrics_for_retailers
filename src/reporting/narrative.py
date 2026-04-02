# src/reporting/narrative.py


from __future__ import annotations

import pandas as pd
import numpy as np


def format_pct(value: float) -> str:
    if pd.isna(value):
        return "N/A"
    return f"{value:.1%}"


def format_num(value: float) -> str:
    if pd.isna(value):
        return "N/A"
    return f"{value:,.2f}"


def build_executive_narrative(
    executive_summary_df: pd.DataFrame,
    scorecard_df: pd.DataFrame,
) -> str:
    """
    Build a short executive paragraph.
    """
    if executive_summary_df is None or executive_summary_df.empty:
        return "Executive summary unavailable."

    row = executive_summary_df.iloc[0]
    overall_score = row.get("overall_score", np.nan)
    overall_label = row.get("overall_label", "unknown")
    top_issue = row.get("top_priority_issue", "No priority issue identified.")
    top_action = row.get("top_priority_recommendation", "No recommendation generated.")

    weak_dimensions = []
    if scorecard_df is not None and not scorecard_df.empty and {"dimension", "score"}.issubset(scorecard_df.columns):
        weak_dimensions = (
            scorecard_df.sort_values("score", ascending=True)
            .head(3)["dimension"]
            .tolist()
        )

    weak_dims_text = ", ".join(weak_dimensions) if weak_dimensions else "no major weak dimensions identified"

    return (
        f"The business is currently rated '{overall_label}' with an overall health score of "
        f"{format_num(overall_score)}. The weakest dimensions are {weak_dims_text}. "
        f"The highest-priority issue is: {top_issue}. Recommended immediate action: {top_action}"
    )


def build_kpi_narrative(
    kpi_snapshot_df: pd.DataFrame,
) -> str:
    """
    Build a compact KPI narrative.
    """
    if kpi_snapshot_df is None or kpi_snapshot_df.empty:
        return "KPI summary unavailable."

    row = kpi_snapshot_df.iloc[0]

    revenue = row.get("total_revenue", np.nan)
    profit = row.get("total_gross_profit", np.nan)
    margin = row.get("gross_margin_pct", np.nan)
    basket = row.get("avg_basket_value", np.nan)
    stock_value = row.get("total_stock_value_cost", np.nan)

    return (
        f"Observed sales generated revenue of {format_num(revenue)} and gross profit of "
        f"{format_num(profit)}, with a gross margin of {format_pct(margin)}. "
        f"Average basket value was {format_num(basket)}. "
        f"Inventory currently holds an estimated cost value of {format_num(stock_value)}."
    )


def build_issue_highlights_narrative(
    prioritized_recommendations_df: pd.DataFrame,
) -> str:
    """
    Build a short list-like paragraph of issue highlights.
    """
    if prioritized_recommendations_df is None or prioritized_recommendations_df.empty:
        return "No major issue highlights were generated."

    headlines = prioritized_recommendations_df["headline"].head(3).tolist()
    if not headlines:
        return "No major issue highlights were generated."

    return "Top issue highlights: " + " | ".join(headlines)


def build_data_quality_narrative(
    data_quality_summary_df: pd.DataFrame,
) -> str:
    """
    Build a small note on data reliability.
    """
    if data_quality_summary_df is None or data_quality_summary_df.empty:
        return "Data quality summary was not available."

    problem_bits = []

    for _, row in data_quality_summary_df.iterrows():
        dataset = row.get("dataset_name", "dataset")
        missing_sku_rate = row.get("missing_sku_rate", 0)
        missing_date_rate = row.get("missing_date_rate", 0)
        negative_stock_rate = row.get("negative_stock_rate", 0)

        if pd.notna(missing_sku_rate) and missing_sku_rate > 0:
            problem_bits.append(f"{dataset} missing SKU rate {format_pct(missing_sku_rate)}")
        if pd.notna(missing_date_rate) and missing_date_rate > 0:
            problem_bits.append(f"{dataset} missing date rate {format_pct(missing_date_rate)}")
        if pd.notna(negative_stock_rate) and negative_stock_rate > 0:
            problem_bits.append(f"{dataset} negative stock rate {format_pct(negative_stock_rate)}")

    if not problem_bits:
        return "Data quality appears broadly acceptable for the current diagnostic run."

    return "Data quality caution: " + "; ".join(problem_bits) + "."