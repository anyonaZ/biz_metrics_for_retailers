# src/reporting/export_payload.py


from __future__ import annotations

from pathlib import Path
import pandas as pd


def build_report_payload(
    executive_summary_df: pd.DataFrame,
    scorecard_df: pd.DataFrame,
    prioritized_recommendations_df: pd.DataFrame,
    kpi_snapshot_df: pd.DataFrame,
    narratives: dict[str, str],
    chart_paths: dict[str, str | Path | None],
) -> dict:
    """
    Build a simple Python dict payload for report generation or later PDF export.
    """
    return {
        "executive_summary": executive_summary_df.to_dict(orient="records") if executive_summary_df is not None else [],
        "scorecard": scorecard_df.to_dict(orient="records") if scorecard_df is not None else [],
        "recommendations": prioritized_recommendations_df.to_dict(orient="records") if prioritized_recommendations_df is not None else [],
        "kpi_snapshot": kpi_snapshot_df.to_dict(orient="records") if kpi_snapshot_df is not None else [],
        "narratives": narratives,
        "chart_paths": {k: str(v) if v is not None else None for k, v in chart_paths.items()},
    }