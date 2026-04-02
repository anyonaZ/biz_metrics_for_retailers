# src/utils/io_helpers.py

from pathlib import Path
import pandas as pd


def ensure_directories(paths: list[Path]) -> None:
    """Create directories if they do not already exist."""
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)


def read_file(file_path: Path) -> pd.DataFrame:
    """Read a supported file format into a pandas DataFrame."""
    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(file_path)
    if suffix in [".xlsx", ".xls"]:
        return pd.read_excel(file_path)
    if suffix == ".parquet":
        return pd.read_parquet(file_path)

    raise ValueError(f"Unsupported file type: {suffix}")


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize raw column names to lowercase snake_case-ish."""
    df = df.copy()
    df.columns = [
        str(col).strip().lower().replace(" ", "_").replace("-", "_")
        for col in df.columns
    ]
    return df