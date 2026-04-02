# config/business_thresholds.py

# Business thresholds for retail metrics and alerts

BUSINESS_THRESHOLDS = {
    "inventory": {
        "dead_stock_days_default": 60,
        "slow_moving_days_default": 30,
        "low_stock_cover_days": 7,
        "high_stock_cover_days": 45,
    },
    "margin": {
        "low_margin_pct": 0.10,         # 10%
        "healthy_margin_pct": 0.25,     # 25%
        "high_discount_pct": 0.15,      # 15%
    },
    "shrinkage": {
        "warning_shrinkage_pct": 0.01,  # 1%
        "critical_shrinkage_pct": 0.03, # 3%
    },
    "returns": {
        "warning_return_rate": 0.02,    # 2%
        "critical_return_rate": 0.05,   # 5%
    },
    "pricing": {
        "price_variance_warning_pct": 0.05,
        "price_variance_critical_pct": 0.10,
    },
    "suppliers": {
        "lead_time_warning_days": 7,
        "lead_time_critical_days": 14,
        "fill_rate_warning": 0.90,
        "fill_rate_critical": 0.75,
    },
    "cashier_risk": {
        "void_rate_warning": 0.02,
        "void_rate_critical": 0.05,
        "refund_rate_warning": 0.02,
        "refund_rate_critical": 0.05,
        "discount_rate_warning": 0.10,
        "discount_rate_critical": 0.20,
    },
}

# Optional category-specific overrides
CATEGORY_THRESHOLD_OVERRIDES = {
    "Beverages": {
        "dead_stock_days_default": 30,
        "high_stock_cover_days": 21,
    },
    "Fresh Produce": {
        "dead_stock_days_default": 7,
        "slow_moving_days_default": 3,
        "high_stock_cover_days": 5,
    },
    "Electronics": {
        "dead_stock_days_default": 120,
        "slow_moving_days_default": 60,
        "high_stock_cover_days": 90,
    },
    "Household": {
        "dead_stock_days_default": 90,
        "high_stock_cover_days": 60,
    },
}