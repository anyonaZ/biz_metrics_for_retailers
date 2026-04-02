# src/intake/validator.py


from __future__ import annotations

from typing import Dict, Any, Optional
import pandas as pd

from config.schema_definitions import (
    TABLE_SCHEMAS,
    COLUMN_ALIASES,
    FIELD_HINTS,
    AUTO_MAP_CONFIG,
)
from src.intake.auto_mapper import auto_map_dataframe


def validate_dataset(df: pd.DataFrame, dataset_name: str) -> dict:
    """
    Validate a single dataset after column auto-mapping.
    """
    mapped_df, mapping_result = auto_map_dataframe(
        df=df,
        dataset_name=dataset_name,
        column_aliases=COLUMN_ALIASES,
        table_schemas=TABLE_SCHEMAS,
        field_hints=FIELD_HINTS,
        auto_accept_threshold=AUTO_MAP_CONFIG["auto_accept_threshold"],
        review_threshold=AUTO_MAP_CONFIG["review_threshold"],
    )

    required_fields = TABLE_SCHEMAS[dataset_name]["required"]
    missing_required = [col for col in required_fields if col not in mapped_df.columns]

    return {
        "dataset_name": dataset_name,
        "validated_df": mapped_df,
        "mapping_result": mapping_result,
        "validation": {
            "is_valid": len(missing_required) == 0,
            "missing_required": missing_required,
        },
    }


def validate_available_datasets(
    datasets: Dict[str, Optional[pd.DataFrame]]
) -> Dict[str, dict]:
    """
    Validate only datasets that actually exist.
    """
    validated = {}

    for dataset_name, df in datasets.items():
        if df is None:
            continue

        if dataset_name not in TABLE_SCHEMAS:
            continue

        validated[dataset_name] = validate_dataset(df, dataset_name)

    return validated


def validate_loaded_datasets(loaded: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, Any]]:
    """
    Backward-compatible wrapper for older notebooks.

    Uses the new dataset-aware validation flow.
    """
    datasets = {name: df for name, df in loaded.items()}
    return validate_available_datasets(datasets)


def build_alias_lookup() -> dict[str, str]:
    """
    Reverse COLUMN_ALIASES so raw alias -> canonical name.
    """
    alias_lookup = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            alias_lookup[alias.lower()] = canonical

    return alias_lookup


def standardize_columns_by_alias(df: pd.DataFrame) -> pd.DataFrame:
    """
    Rename columns to canonical names where aliases are recognized.
    """
    df = df.copy()
    alias_lookup = build_alias_lookup()

    rename_map = {}
    for col in df.columns:
        canonical = alias_lookup.get(col.lower())
        if canonical:
            rename_map[col] = canonical

    return df.rename(columns=rename_map)


def validate_required_columns(df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
    """
    Validate required columns for a dataset.
    """
    schema = TABLE_SCHEMAS.get(dataset_name, {})
    required = schema.get("required", [])

    present = set(df.columns)
    missing = [col for col in required if col not in present]

    return {
        "dataset_name": dataset_name,
        "required_columns": required,
        "present_columns": list(df.columns),
        "missing_required_columns": missing,
        "is_valid": len(missing) == 0,
    }


def profile_dataframe(df: pd.DataFrame, dataset_name: str) -> pd.DataFrame:
    """
    Basic profiling summary for a DataFrame.
    """
    rows = []

    for col in df.columns:
        rows.append(
            {
                "dataset_name": dataset_name,
                "column_name": col,
                "dtype": str(df[col].dtype),
                "non_null_count": int(df[col].notna().sum()),
                "null_count": int(df[col].isna().sum()),
                "null_pct": float(df[col].isna().mean()),
                "unique_count": int(df[col].nunique(dropna=True)),
            }
        )

    return pd.DataFrame(rows)


def build_validation_summary(validated: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
    """
    Produce a summary table of validation results.
    """
    rows = []

    for dataset_name, payload in validated.items():
        validation = payload["validation"]
        validated_df = payload["validated_df"]

        rows.append(
            {
                "dataset_name": dataset_name,
                "is_valid": validation["is_valid"],
                "missing_required_columns": ", ".join(validation["missing_required"]),
                "column_count": len(validated_df.columns),
            }
        )

    return pd.DataFrame(rows)