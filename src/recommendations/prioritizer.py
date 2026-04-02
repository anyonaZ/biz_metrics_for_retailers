# src/recommendations/prioritizer.py


from __future__ import annotations

import pandas as pd
import numpy as np

from src.scoring.severity import severity_from_rank


def prioritize_recommendations(recommendations_df: pd.DataFrame) -> pd.DataFrame:
    """
    Rank recommendations by severity driver and assign severity labels.
    """
    if recommendations_df is None or recommendations_df.empty:
        return pd.DataFrame()

    df = recommendations_df.copy()
    df["severity_driver"] = pd.to_numeric(df["severity_driver"], errors="coerce")
    df["severity"] = severity_from_rank(df["severity_driver"], reverse=True)
    df = df.sort_values("severity_driver", ascending=False).reset_index(drop=True)
    df["priority_rank"] = range(1, len(df) + 1)

    return df