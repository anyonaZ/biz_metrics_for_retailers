# config/report_config.py


from pathlib import Path

from config.settings import BASE_DIR


TEMPLATES_DIR = BASE_DIR / "templates"
REPORT_TEMPLATES_DIR = TEMPLATES_DIR / "report"


# ---------------------------------------------------
# BIZ METRICS BRAND SETTINGS
# ---------------------------------------------------
REPORT_BRAND = {
    "company_name": "Biz Metrics",
    "tagline": "Retail Health. Profit Clarity. Actionable Growth.",
    "primary_color": "#0B1F3A",   # deep blue-black
    "secondary_color": "#1F4E79", # executive blue
    "accent_color": "#2F80ED",    # brighter blue
    "text_color": "#111111",
    "muted_text_color": "#555555",
    "currency": "KES",
    "prepared_by": "Biz Metrics",
    "contact_phone": "0716320014",
    "contact_email": "ogadazaddock@gmail.com",
    "website": "",
}

# ---------------------------------------------------
# DEFAULT CLIENT REPORT SETTINGS
# ---------------------------------------------------
DEFAULT_CLIENT_METADATA = {
    "client_name": "Retail Client",
    "report_title": "Retail Health Diagnostic Report",
    "report_subtitle": "Business Performance, Leakage Detection, and Action Priorities",
    "industry": "Supermarket / Retail",
    "branch_scope": "All available branches",
    "analysis_period": "Current loaded dataset period",
    "prepared_for": "Management",
    "prepared_by": REPORT_BRAND["prepared_by"],
}

# ---------------------------------------------------
# OPTIONAL ASSET PATHS
# ---------------------------------------------------
ASSETS_DIR = BASE_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "biz_metrics_logo.png"   # optional
COVER_IMAGE_PATH = ASSETS_DIR / "report_cover_image.png"  # optional

# ---------------------------------------------------
# REPORT SECTION ORDER
# ---------------------------------------------------
REPORT_SECTION_ORDER = [
    "cover_page",
    "one_page_diagnosis",
    "executive_summary",
    "kpi_snapshot",
    "dimension_scores",
    "issue_highlights",
    "recommendations",
    "data_quality_note",
    "conclusion_page",
]

REPORT_CSS_PATH = ASSETS_DIR / "report.css"