# src/reporting/pdf_layout_payload.py


from __future__ import annotations

from config.report_config import REPORT_SECTION_ORDER


def build_pdf_ready_layout_payload(
    client_metadata: dict,
    report_sections: dict,
    chart_paths: dict,
    conclusion_payload: dict,
) -> dict:
    """
    Build a layout-friendly payload for future PDF rendering.
    """
    return {
        "client_metadata": client_metadata,
        "section_order": REPORT_SECTION_ORDER,
        "report_sections": report_sections,
        "charts": {k: str(v) if v is not None else None for k, v in chart_paths.items()},
        "conclusion_page": conclusion_payload,
    }