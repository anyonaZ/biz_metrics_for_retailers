# src/scoring/risk_labels.py


from __future__ import annotations

import pandas as pd
import numpy as np


def label_health_score(score: float) -> str:
    """
    Convert a 0-100 health score into a business label.
    """
    if pd.isna(score):
        return "unknown"
    if score >= 85:
        return "excellent"
    if score >= 70:
        return "stable_but_leaking"
    if score >= 50:
        return "at_risk"
    return "critical"


def label_dimension_score(score: float) -> str:
    """
    Convert a dimension-level score into a lighter-weight label.
    """
    if pd.isna(score):
        return "unknown"
    if score >= 80:
        return "strong"
    if score >= 65:
        return "acceptable"
    if score >= 45:
        return "weak"
    return "critical"