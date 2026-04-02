# src/reporting/branding.py


from __future__ import annotations

import pandas as pd

from config.report_config import REPORT_BRAND, DEFAULT_CLIENT_METADATA


def build_client_metadata(overrides: dict | None = None) -> dict:
    """
    Merge default client metadata with any provided overrides.
    """
    metadata = DEFAULT_CLIENT_METADATA.copy()
    if overrides:
        metadata.update(overrides)

    metadata["brand_company_name"] = REPORT_BRAND["company_name"]
    metadata["brand_tagline"] = REPORT_BRAND["tagline"]
    metadata["brand_primary_color"] = REPORT_BRAND["primary_color"]
    metadata["brand_secondary_color"] = REPORT_BRAND["secondary_color"]
    metadata["brand_accent_color"] = REPORT_BRAND["accent_color"]
    metadata["brand_currency"] = REPORT_BRAND["currency"]
    metadata["brand_contact_phone"] = REPORT_BRAND["contact_phone"]
    metadata["brand_contact_email"] = REPORT_BRAND["contact_email"]
    metadata["brand_website"] = REPORT_BRAND["website"]

    return metadata


def build_cover_page_payload(client_metadata: dict) -> dict:
    """
    Build cover page content payload.
    """
    return {
        "report_title": client_metadata.get("report_title"),
        "report_subtitle": client_metadata.get("report_subtitle"),
        "client_name": client_metadata.get("client_name"),
        "industry": client_metadata.get("industry"),
        "branch_scope": client_metadata.get("branch_scope"),
        "analysis_period": client_metadata.get("analysis_period"),
        "prepared_for": client_metadata.get("prepared_for"),
        "prepared_by": client_metadata.get("prepared_by"),
        "brand_company_name": client_metadata.get("brand_company_name"),
        "brand_tagline": client_metadata.get("brand_tagline"),
        "contact_phone": client_metadata.get("brand_contact_phone"),
        "contact_email": client_metadata.get("brand_contact_email"),
        "website": client_metadata.get("brand_website"),
    }


def build_conclusion_page_payload(
    executive_summary_df: pd.DataFrame,
    prioritized_recommendations_df: pd.DataFrame,
    client_metadata: dict,
) -> dict:
    """
    Build a conclusion page payload.
    """
    overall_score = None
    overall_label = None

    if executive_summary_df is not None and not executive_summary_df.empty:
        overall_score = executive_summary_df["overall_score"].iloc[0] if "overall_score" in executive_summary_df.columns else None
        overall_label = executive_summary_df["overall_label"].iloc[0] if "overall_label" in executive_summary_df.columns else None

    top_recommendations = []
    if prioritized_recommendations_df is not None and not prioritized_recommendations_df.empty:
        top_recommendations = prioritized_recommendations_df["recommendation"].head(3).tolist()

    return {
        "client_name": client_metadata.get("client_name"),
        "overall_score": overall_score,
        "overall_label": overall_label,
        "closing_message": (
            "This diagnostic identifies where profit, pricing discipline, inventory health, "
            "and operating control can be improved. Immediate action on the top priorities "
            "will produce the fastest commercial impact."
        ),
        "next_steps": top_recommendations,
        "prepared_by": client_metadata.get("prepared_by"),
        "brand_company_name": client_metadata.get("brand_company_name"),
        "contact_phone": client_metadata.get("brand_contact_phone"),
        "contact_email": client_metadata.get("brand_contact_email"),
    }