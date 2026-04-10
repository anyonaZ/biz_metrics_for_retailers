# config/settings.py

from pathlib import Path

# ---------------------------------------------------
# BASE PROJECT PATHS
# ---------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
CLEANED_DATA_DIR = DATA_DIR / "cleaned"
REFERENCE_DATA_DIR = DATA_DIR / "reference"
EXPORT_DATA_DIR = DATA_DIR / "exports"

OUTPUT_DIR = BASE_DIR / "outputs"
# Backward-compatible alias for notebooks/modules that still use the plural name.
OUTPUTS_DIR = OUTPUT_DIR
DIAGNOSTICS_DIR = OUTPUT_DIR / "diagnostics"
TABLES_DIR = OUTPUT_DIR / "tables"
CHARTS_DIR = OUTPUT_DIR / "charts"
REPORTS_DIR = OUTPUT_DIR / "reports"
SCORECARDS_DIR = OUTPUT_DIR / "scorecards"

NOTEBOOKS_DIR = BASE_DIR / "notebooks"

# ---------------------------------------------------
# FILE FORMATS
# ---------------------------------------------------
SUPPORTED_FILE_TYPES = [".csv", ".xlsx", ".xls", ".parquet"]

# ---------------------------------------------------
# DEFAULT BUSINESS SETTINGS
# ---------------------------------------------------
DEFAULT_CURRENCY = "KES"
DEFAULT_BUSINESS_NAME = "Biz Metrics Retail Client"
DEFAULT_DATE_COLUMN_CANDIDATES = [
    "date",
    "transaction_date",
    "sale_date",
    "snapshot_date",
    "order_date",
    "received_date",
]

# ---------------------------------------------------
# EXPECTED RAW FILE LOGICAL NAMES
# These are business-friendly labels, not filenames.
# ---------------------------------------------------
CORE_DATASETS = {
    "sales": ["sales", "transactions", "pos_sales", "retail_sales"],
    "products": ["products", "product_master", "items", "sku_master"],
    "inventory": ["inventory", "stock", "stock_snapshot", "stock_ledger"],
    "purchases": ["purchases", "grn", "goods_received", "purchase_orders"],
    "returns": ["returns", "refunds", "sales_returns"],
    "promotions": ["promotions", "price_changes", "promos"],
    "suppliers": ["suppliers", "vendor_master", "supplier_master"],
    "branches": ["branches", "branch_master", "stores"],
    "staff": ["staff", "cashiers", "employees"],
}

# ---------------------------------------------------
# DIRECTORIES TO AUTO-CREATE
# ---------------------------------------------------
REQUIRED_DIRS = [
    RAW_DATA_DIR,
    CLEANED_DATA_DIR,
    REFERENCE_DATA_DIR,
    EXPORT_DATA_DIR,
    DIAGNOSTICS_DIR,
    TABLES_DIR,
    CHARTS_DIR,
    REPORTS_DIR,
    SCORECARDS_DIR,
]
