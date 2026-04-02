# src/intake/loader.py

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional
import pandas as pd

from config.settings import RAW_DATA_DIR, SUPPORTED_FILE_TYPES
from src.utils.io_helpers import read_file, normalize_column_names


def load_optional_csv(file_path: Path, **kwargs) -> Optional[pd.DataFrame]:
    """
    Load a CSV if it exists, otherwise return None.
    """
    if not file_path.exists():
        return None
    return pd.read_csv(file_path, **kwargs)


def load_cleaned_datasets(cleaned_dir: Path) -> Dict[str, Optional[pd.DataFrame]]:
    """
    Load cleaned datasets in a modular way.

    Rules:
    - sales_clean.csv is required
    - all other cleaned datasets are optional
    """
    sales_path = cleaned_dir / "sales_clean.csv"
    if not sales_path.exists():
        raise FileNotFoundError(f"Required cleaned dataset missing: {sales_path}")

    datasets = {
        "sales": pd.read_csv(sales_path, dayfirst=True),
        "products": load_optional_csv(cleaned_dir / "products_clean.csv"),
        "inventory": load_optional_csv(cleaned_dir / "inventory_clean.csv", dayfirst=True),
        "purchases": load_optional_csv(cleaned_dir / "purchases_clean.csv", dayfirst=True),
        "returns": load_optional_csv(cleaned_dir / "returns_clean.csv", dayfirst=True),
        "promotions": load_optional_csv(cleaned_dir / "promotions_clean.csv", dayfirst=True),
        "suppliers": load_optional_csv(cleaned_dir / "suppliers_clean.csv"),
        "branches": load_optional_csv(cleaned_dir / "branches_clean.csv"),
        "staff": load_optional_csv(cleaned_dir / "staff_clean.csv"),
    }

    return datasets


def scan_raw_files(raw_dir: Path = RAW_DATA_DIR) -> list[Path]:
    """Return all supported raw files from the raw data directory."""
    files = []
    for path in raw_dir.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED_FILE_TYPES:
            files.append(path)
    return sorted(files)


def infer_dataset_name(file_path: Path) -> str:
    """
    Infer logical dataset name from filename.
    Example: sales_jan.xlsx -> sales
    """
    stem = file_path.stem.strip().lower()

    sales_aliases = [
        "sale",
        "sales",
        "transaction",
        "transactions",
        "pos",
        "supermarket analysis",
        "super market analysis",
        "market analysis",
    ]
    product_aliases = ["product", "products", "item", "items", "sku"]
    inventory_aliases = ["invent", "inventory", "stock", "stocks"]
    purchase_aliases = ["purchase", "purchases", "grn", "goods_received"]
    return_aliases = ["return", "returns", "refund", "refunds"]
    promo_aliases = ["promo", "promotion", "price_change"]
    supplier_aliases = ["supplier", "suppliers", "vendor", "vendors"]
    branch_aliases = ["branch", "branches", "store", "stores"]
    staff_aliases = ["staff", "cashier", "employee", "employees"]

    if any(alias in stem for alias in sales_aliases):
        return "sales"
    if any(alias in stem for alias in product_aliases):
        return "products"
    if any(alias in stem for alias in inventory_aliases):
        return "inventory"
    if any(alias in stem for alias in purchase_aliases):
        return "purchases"
    if any(alias in stem for alias in return_aliases):
        return "returns"
    if any(alias in stem for alias in promo_aliases):
        return "promotions"
    if any(alias in stem for alias in supplier_aliases):
        return "suppliers"
    if any(alias in stem for alias in branch_aliases):
        return "branches"
    if any(alias in stem for alias in staff_aliases):
        return "staff"

    return "unknown"


def load_folder_files(raw_dir: Path = RAW_DATA_DIR) -> Dict[str, pd.DataFrame]:
    """
    Load all supported files in the raw folder and return
    a dict of inferred dataset name -> DataFrame.

    If multiple files map to same dataset, later files overwrite earlier ones.
    That is acceptable for v1, but later we may stack or merge intelligently.
    """
    loaded = {}
    files = scan_raw_files(raw_dir)

    for file_path in files:
        dataset_name = infer_dataset_name(file_path)
        df = read_file(file_path)
        df = normalize_column_names(df)
        loaded[dataset_name] = df

    return loaded


def register_loaded_files(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """
    Produce a registry DataFrame describing raw files discovered.
    """
    rows = []

    for file_path in scan_raw_files(raw_dir):
        dataset_name = infer_dataset_name(file_path)
        rows.append(
            {
                "file_name": file_path.name,
                "dataset_name": dataset_name,
                "file_type": file_path.suffix.lower(),
                "file_size_bytes": file_path.stat().st_size,
            }
        )

    return pd.DataFrame(rows)