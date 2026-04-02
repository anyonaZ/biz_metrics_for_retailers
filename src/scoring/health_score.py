# src/scoring/health_score.py


from __future__ import annotations

import pandas as pd
import numpy as np

from src.scoring.risk_labels import label_health_score, label_dimension_score


HEALTH_SCORE_WEIGHTS = {
    "sales_strength": 15,
    "margin_quality": 20,
    "inventory_health": 20,
    "shrinkage_control": 15,
    "pricing_discipline": 10,
    "supplier_reliability": 10,
    "branch_staff_efficiency": 10,
}


def clamp_score(value: float, min_value: float = 0, max_value: float = 100) -> float:
    if pd.isna(value):
        return np.nan
    return float(max(min_value, min(max_value, value)))


def score_sales_strength(
    sales_overview_df: pd.DataFrame,
    sales_trend_df: pd.DataFrame,
) -> float:
    if sales_overview_df is None or sales_overview_df.empty:
        return np.nan

    score = 50.0

    row = sales_overview_df.iloc[0]

    avg_basket_value = row.get("avg_basket_value", np.nan)
    gross_margin_pct = row.get("gross_margin_pct", np.nan)

    if pd.notna(avg_basket_value):
        if avg_basket_value > 1000:
            score += 15
        elif avg_basket_value > 500:
            score += 10
        elif avg_basket_value > 250:
            score += 5

    if pd.notna(gross_margin_pct):
        if gross_margin_pct >= 0.25:
            score += 15
        elif gross_margin_pct >= 0.15:
            score += 8

    if sales_trend_df is not None and not sales_trend_df.empty and "revenue_growth_pct" in sales_trend_df.columns:
        growth = sales_trend_df["revenue_growth_pct"].dropna().tail(3).mean()
        if pd.notna(growth):
            if growth > 0.10:
                score += 20
            elif growth > 0.03:
                score += 10
            elif growth < -0.10:
                score -= 20
            elif growth < -0.03:
                score -= 10

    return clamp_score(score)


def score_margin_quality(
    margin_overview_df: pd.DataFrame,
    discount_pressure_df: pd.DataFrame,
) -> float:
    if margin_overview_df is None or margin_overview_df.empty:
        return np.nan

    row = margin_overview_df.iloc[0]
    score = 50.0

    gross_margin_pct = row.get("gross_margin_pct", np.nan)
    discount_pct = row.get("discount_pct_of_revenue", np.nan)

    if pd.notna(gross_margin_pct):
        if gross_margin_pct >= 0.30:
            score += 25
        elif gross_margin_pct >= 0.20:
            score += 15
        elif gross_margin_pct >= 0.10:
            score += 5
        else:
            score -= 20

    if pd.notna(discount_pct):
        if discount_pct <= 0.03:
            score += 15
        elif discount_pct <= 0.08:
            score += 8
        elif discount_pct >= 0.15:
            score -= 15

    if discount_pressure_df is not None and not discount_pressure_df.empty and "discount_pressure_flag" in discount_pressure_df.columns:
        share = discount_pressure_df["discount_pressure_flag"].mean()
        if pd.notna(share):
            score -= min(20, share * 100)

    return clamp_score(score)


def score_inventory_health(
    stock_cover_df: pd.DataFrame,
    dead_slow_stock_df: pd.DataFrame,
) -> float:
    score = 50.0

    if stock_cover_df is not None and not stock_cover_df.empty and "stock_cover_days" in stock_cover_df.columns:
        median_cover = stock_cover_df["stock_cover_days"].replace([np.inf, -np.inf], np.nan).median()
        if pd.notna(median_cover):
            if median_cover <= 21:
                score += 20
            elif median_cover <= 45:
                score += 10
            elif median_cover > 90:
                score -= 20
            elif median_cover > 60:
                score -= 10

    if dead_slow_stock_df is not None and not dead_slow_stock_df.empty:
        dead_share = dead_slow_stock_df["is_dead_stock"].mean() if "is_dead_stock" in dead_slow_stock_df.columns else np.nan
        slow_share = dead_slow_stock_df["is_slow_moving"].mean() if "is_slow_moving" in dead_slow_stock_df.columns else np.nan

        if pd.notna(dead_share):
            score -= min(25, dead_share * 100)
        if pd.notna(slow_share):
            score -= min(15, slow_share * 50)

    return clamp_score(score)


def score_shrinkage_control(
    shrinkage_by_branch_df: pd.DataFrame,
    stock_variance_by_branch_df: pd.DataFrame,
) -> float:
    score = 50.0

    if shrinkage_by_branch_df is not None and not shrinkage_by_branch_df.empty and "damage_expiry_rate_vs_stock" in shrinkage_by_branch_df.columns:
        shrink_rate = shrinkage_by_branch_df["damage_expiry_rate_vs_stock"].replace([np.inf, -np.inf], np.nan).mean()
        if pd.notna(shrink_rate):
            if shrink_rate <= 0.005:
                score += 20
            elif shrink_rate <= 0.01:
                score += 10
            elif shrink_rate >= 0.03:
                score -= 25
            elif shrink_rate >= 0.015:
                score -= 15

    if stock_variance_by_branch_df is not None and not stock_variance_by_branch_df.empty and "variance_rate_vs_stock" in stock_variance_by_branch_df.columns:
        variance_rate = stock_variance_by_branch_df["variance_rate_vs_stock"].replace([np.inf, -np.inf], np.nan).mean()
        if pd.notna(variance_rate):
            if variance_rate <= 0.01:
                score += 15
            elif variance_rate >= 0.05:
                score -= 20
            elif variance_rate >= 0.02:
                score -= 10

    return clamp_score(score)


def score_pricing_discipline(
    pricing_by_branch_df: pd.DataFrame,
) -> float:
    score = 50.0

    if pricing_by_branch_df is not None and not pricing_by_branch_df.empty:
        risk_score = pricing_by_branch_df["pricing_risk_score"].mean() if "pricing_risk_score" in pricing_by_branch_df.columns else np.nan
        avg_variance = pricing_by_branch_df["avg_price_variance_pct"].mean() if "avg_price_variance_pct" in pricing_by_branch_df.columns else np.nan

        if pd.notna(risk_score):
            score -= min(30, risk_score * 3)

        if pd.notna(avg_variance):
            if avg_variance >= -0.01:
                score += 15
            elif avg_variance <= -0.10:
                score -= 20
            elif avg_variance <= -0.05:
                score -= 10

    return clamp_score(score)


def score_supplier_reliability() -> float:
    """
    Placeholder until supplier module is fully integrated.
    """
    return 50.0


def score_branch_staff_efficiency(
    cashier_risk_df: pd.DataFrame,
) -> float:
    score = 50.0

    if cashier_risk_df is not None and not cashier_risk_df.empty and "cashier_risk_score" in cashier_risk_df.columns:
        avg_risk = cashier_risk_df["cashier_risk_score"].mean()
        if pd.notna(avg_risk):
            score -= min(30, avg_risk * 10)

    return clamp_score(score)


def build_health_scorecard(
    sales_overview_df: pd.DataFrame,
    sales_trend_df: pd.DataFrame,
    margin_overview_df: pd.DataFrame,
    discount_pressure_df: pd.DataFrame,
    stock_cover_df: pd.DataFrame,
    dead_slow_stock_df: pd.DataFrame,
    shrinkage_by_branch_df: pd.DataFrame,
    stock_variance_by_branch_df: pd.DataFrame,
    pricing_by_branch_df: pd.DataFrame,
    cashier_risk_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build weighted health scorecard for the business.
    """
    dimension_scores = {
        "sales_strength": score_sales_strength(sales_overview_df, sales_trend_df),
        "margin_quality": score_margin_quality(margin_overview_df, discount_pressure_df),
        "inventory_health": score_inventory_health(stock_cover_df, dead_slow_stock_df),
        "shrinkage_control": score_shrinkage_control(shrinkage_by_branch_df, stock_variance_by_branch_df),
        "pricing_discipline": score_pricing_discipline(pricing_by_branch_df),
        "supplier_reliability": score_supplier_reliability(),
        "branch_staff_efficiency": score_branch_staff_efficiency(cashier_risk_df),
    }

    rows = []
    weighted_total = 0.0
    total_weight = 0.0

    for dimension, weight in HEALTH_SCORE_WEIGHTS.items():
        score = dimension_scores.get(dimension, np.nan)
        label = label_dimension_score(score)

        if pd.notna(score):
            weighted_total += score * weight
            total_weight += weight

        rows.append({
            "dimension": dimension,
            "weight": weight,
            "score": score,
            "label": label,
        })

    overall_score = weighted_total / total_weight if total_weight != 0 else np.nan
    overall_label = label_health_score(overall_score)

    scorecard = pd.DataFrame(rows)
    scorecard["overall_score"] = overall_score
    scorecard["overall_label"] = overall_label

    return scorecard