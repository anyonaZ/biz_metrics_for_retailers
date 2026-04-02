# src/scoring/severity.py


from __future__ import annotations

import pandas as pd
import numpy as np


def severity_from_rank(
    series: pd.Series,
    reverse: bool = True,
) -> pd.Series:
    """
    Convert a numeric series into severity bands based on quantiles.
    Higher values are assumed worse when reverse=True.
    Lower values are assumed worse when reverse=False.
    """
    if series is None or len(series) == 0:
        return pd.Series(dtype="object")

    values = pd.to_numeric(series, errors="coerce")

    if values.notna().sum() == 0:
        return pd.Series(["unknown"] * len(values), index=series.index)

    q10 = values.quantile(0.10)
    q25 = values.quantile(0.25)
    q50 = values.quantile(0.50)
    q75 = values.quantile(0.75)
    q90 = values.quantile(0.90)

    if reverse:
        labels = np.select(
            [
                values >= q90,
                values >= q75,
                values >= q50,
            ],
            [
                "critical",
                "high",
                "moderate",
            ],
            default="low",
        )
    else:
        labels = np.select(
            [
                values <= q10,
                values <= q25,
                values <= q50,
            ],
            [
                "critical",
                "high",
                "moderate",
            ],
            default="low",
        )

    return pd.Series(labels, index=series.index)