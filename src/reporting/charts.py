# src/reporting/charts.py


from __future__ import annotations

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def save_sales_trend_chart(
    sales_trend_df: pd.DataFrame,
    output_path: Path,
) -> Path | None:
    if sales_trend_df is None or sales_trend_df.empty or "year_month" not in sales_trend_df.columns or "total_revenue" not in sales_trend_df.columns:
        return None

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(sales_trend_df["year_month"], sales_trend_df["total_revenue"], marker="o")
    ax.set_title("Monthly Sales Trend")
    ax.set_xlabel("Year-Month")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return output_path


def save_category_revenue_chart(
    sales_by_category_df: pd.DataFrame,
    output_path: Path,
    top_n: int = 10,
) -> Path | None:
    if sales_by_category_df is None or sales_by_category_df.empty or "category" not in sales_by_category_df.columns or "total_revenue" not in sales_by_category_df.columns:
        return None

    df = sales_by_category_df.sort_values("total_revenue", ascending=False).head(top_n)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(df["category"].astype(str), df["total_revenue"])
    ax.set_title(f"Top {top_n} Categories by Revenue")
    ax.set_xlabel("Category")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return output_path


def save_dimension_score_chart(
    scorecard_df: pd.DataFrame,
    output_path: Path,
) -> Path | None:
    if scorecard_df is None or scorecard_df.empty or "dimension" not in scorecard_df.columns or "score" not in scorecard_df.columns:
        return None

    df = scorecard_df[["dimension", "score"]].copy()

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(df["dimension"].astype(str), df["score"])
    ax.set_title("Health Score by Dimension")
    ax.set_xlabel("Dimension")
    ax.set_ylabel("Score")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return output_path