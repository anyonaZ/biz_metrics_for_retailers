# src/reporting/report_sections.py


from __future__ import annotations

import pandas as pd

def round_numeric_records(records: list[dict], digits: int = 2) -> list[dict]:
    """
    Round float-like numeric values inside a list of record dicts.
    """
    rounded = []

    for row in records:
        new_row = {}
        for key, value in row.items():
            if isinstance(value, float):
                new_row[key] = round(value, digits)
            else:
                new_row[key] = value
        rounded.append(new_row)

    return rounded


def build_report_sections(
    cover_page_payload: dict,
    one_page_diagnosis_df: pd.DataFrame,
    one_page_narrative: str,
    executive_summary_df: pd.DataFrame,
    score_summary_df: pd.DataFrame,
    kpi_snapshot_df: pd.DataFrame,
    prioritized_recommendations_df: pd.DataFrame,
    data_quality_summary_df: pd.DataFrame,
    narratives: dict[str, str],
    top_issue_tables: dict[str, pd.DataFrame],
) -> dict:
    """
    Package all major report sections into a structured dict.
    """
    return {
        "cover_page": cover_page_payload,
        "one_page_diagnosis": {
            "table": round_numeric_records(one_page_diagnosis_df.to_dict(orient="records")) if one_page_diagnosis_df is not None else [],
            "narrative": one_page_narrative,
        },
        "executive_summary": round_numeric_records(executive_summary_df.to_dict(orient="records")) if executive_summary_df is not None else [],
        "dimension_scores": round_numeric_records(score_summary_df.to_dict(orient="records")) if score_summary_df is not None else [],
        "kpi_snapshot": round_numeric_records(kpi_snapshot_df.to_dict(orient="records")) if kpi_snapshot_df is not None else [],
        "recommendations": round_numeric_records(prioritized_recommendations_df.to_dict(orient="records")) if prioritized_recommendations_df is not None else [],
        "data_quality_note": {
            "table": round_numeric_records(data_quality_summary_df.to_dict(orient="records")) if data_quality_summary_df is not None else [],
            "narrative": narratives.get("data_quality_narrative", ""),
        },
        "issue_highlights": {
            "narrative": narratives.get("issue_narrative", ""),
            "tables": {
                name: round_numeric_records(df.to_dict(orient="records")) if df is not None else []
                for name, df in top_issue_tables.items()
            },
        },
        "narratives": narratives,
    }