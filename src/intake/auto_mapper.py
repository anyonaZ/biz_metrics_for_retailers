# src/intake/auto_mapper.py


from __future__ import annotations

from config.schema_definitions import (
    TABLE_SCHEMAS,
    COLUMN_ALIASES,
    FIELD_HINTS,
    AUTO_MAP_CONFIG,
    NUMERIC_COLUMNS,
    DATE_COLUMNS,
)

from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Tuple
import re

import pandas as pd


# ============================================================================
# NORMALIZATION HELPERS
# ============================================================================

def normalize_column_name(col: str) -> str:
    """
    Normalize a raw column name into a standard comparison form.

    Example:
        "Invoice ID" -> "invoice id"
        "invoice_id" -> "invoice id"
        "Tax 5%" -> "tax 5"
    """
    col = str(col).strip().lower()
    col = col.replace("_", " ").replace("-", " ")
    col = re.sub(r"[^\w\s]", "", col)   # remove punctuation
    col = re.sub(r"\s+", " ", col).strip()
    return col


def safe_non_null_sample(series: pd.Series, max_samples: int = 25) -> List[Any]:
    """
    Return up to max_samples non-null sample values from a series.
    """
    if series is None:
        return []
    return series.dropna().head(max_samples).tolist()


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ColumnMappingDecision:
    raw_column: str
    normalized_column: str
    canonical_column: Optional[str]
    confidence: float
    accepted: bool
    method: str
    reasons: List[str]


@dataclass
class AutoMappingResult:
    dataset_name: str
    accepted_mapping: Dict[str, str]
    diagnostics: List[ColumnMappingDecision]
    unmapped_columns: List[str]
    missing_required_after_mapping: List[str]


# ============================================================================
# DEFAULT FIELD HINTS
# These are semantic clues used when exact aliases fail.
# ============================================================================

DEFAULT_FIELD_HINTS: Dict[str, List[str]] = {
    "transaction_id": [
        "transaction", "txn", "invoice", "receipt", "sale id", "bill", "order"
    ],
    "transaction_date": [
        "date", "transaction date", "sale date", "txn date"
    ],
    "transaction_time": [
        "time", "transaction time", "sale time", "txn time"
    ],
    "branch_id": [
        "branch", "store", "shop", "outlet"
    ],
    "cashier_id": [
        "cashier", "staff", "employee", "teller", "user"
    ],
    "customer_id": [
        "customer", "client", "member"
    ],
    "sku": [
        "sku", "item code", "product code", "stock code", "barcode"
    ],
    "product_name": [
        "product", "item", "description", "product line", "line"
    ],
    "category": [
        "category", "product category", "department", "section"
    ],
    "quantity": [
        "quantity", "qty", "units", "units sold", "count"
    ],
    "unit_price": [
        "unit price", "price", "selling price", "rate"
    ],
    "gross_sales": [
        "gross sales", "gross amount", "sales before discount", "subtotal"
    ],
    "discount_amount": [
        "discount", "discount amount", "discount value", "markdown"
    ],
    "net_sales": [
        "sales", "net sales", "amount", "total", "line total", "revenue"
    ],
    "tax_amount": [
        "tax", "vat", "tax amount", "gst"
    ],
    "cost_of_goods_sold": [
        "cogs", "cost", "cost of goods sold", "cost amount"
    ],
    "gross_profit": [
        "profit", "gross profit", "gross income", "margin income"
    ],
    "payment_method": [
        "payment", "payment method", "payment type", "tender", "tender type"
    ],
    "promo_flag": [
        "promo", "promotion", "promotion flag", "is promo"
    ],
    "void_flag": [
        "void", "voided", "is void", "void flag"
    ],
}


# ============================================================================
# VALUE PATTERN HEURISTICS
# ============================================================================

def looks_like_date(values: List[Any]) -> bool:
    """
    Heuristic: do sample values look like dates?
    """
    if not values:
        return False

    parsed = 0
    for v in values:
        try:
            pd.to_datetime(v, errors="raise")
            parsed += 1
        except Exception:
            continue

    return parsed >= max(1, int(len(values) * 0.6))


def looks_like_time(values: List[Any]) -> bool:
    """
    Heuristic: do values look like times?
    """
    if not values:
        return False

    pattern = re.compile(r"^\d{1,2}:\d{2}(:\d{2})?\s*([ap]m)?$", re.IGNORECASE)
    matched = 0
    for v in values:
        s = str(v).strip()
        if pattern.match(s):
            matched += 1

    return matched >= max(1, int(len(values) * 0.5))


def looks_like_transaction_id(values: List[Any]) -> bool:
    """
    Heuristic for invoice / receipt / transaction IDs.
    Example: 750-67-8428
    """
    if not values:
        return False

    matched = 0
    for v in values:
        s = str(v).strip()
        if re.match(r"^[A-Za-z0-9\-\/]{6,}$", s):
            matched += 1

    return matched >= max(1, int(len(values) * 0.6))


def looks_like_payment_method(values: List[Any]) -> bool:
    """
    Heuristic for payment method columns.
    """
    if not values:
        return False

    known = {
        "cash", "credit card", "debit card", "card",
        "ewallet", "mobile money", "mpesa", "bank transfer"
    }
    matched = 0
    for v in values:
        s = str(v).strip().lower()
        if s in known:
            matched += 1

    return matched >= max(1, int(len(values) * 0.5))


def looks_numeric(series: pd.Series, threshold: float = 0.7) -> bool:
    """
    Check if a series is mostly numeric after coercion.
    """
    if series is None or series.empty:
        return False

    coerced = pd.to_numeric(series, errors="coerce")
    ratio = coerced.notna().mean()
    return ratio >= threshold


def looks_money_like(series: pd.Series, threshold: float = 0.7) -> bool:
    """
    Check if a series is mostly numeric and has non-trivial monetary-looking values.
    """
    if series is None or series.empty:
        return False

    coerced = pd.to_numeric(series, errors="coerce")
    valid = coerced.dropna()
    if valid.empty:
        return False

    ratio = coerced.notna().mean()
    if ratio < threshold:
        return False

    return valid.abs().mean() > 1


# ============================================================================
# ALIAS INDEX
# ============================================================================

def build_alias_index(column_aliases: Dict[str, List[str]]) -> Dict[str, str]:
    """
    Build reverse lookup: normalized raw alias -> canonical column.
    """
    alias_index: Dict[str, str] = {}

    for canonical_col, aliases in column_aliases.items():
        for alias in aliases:
            alias_index[normalize_column_name(alias)] = canonical_col

        # also allow canonical name itself
        alias_index[normalize_column_name(canonical_col)] = canonical_col

    return alias_index


# ============================================================================
# SCORING LOGIC
# ============================================================================

def score_column_candidate(
    raw_column: str,
    series: pd.Series,
    canonical_field: str,
    alias_index: Dict[str, str],
    field_hints: Dict[str, List[str]],
) -> Tuple[float, str, List[str]]:
    """
    Score how likely raw_column maps to canonical_field.

    Returns:
        (score, method, reasons)
    """
    normalized = normalize_column_name(raw_column)
    values = safe_non_null_sample(series)

    score = 0.0
    reasons: List[str] = []
    methods: List[str] = []

    # 1. Exact/normalized alias match
    if normalized in alias_index and alias_index[normalized] == canonical_field:
        score += 1.0
        reasons.append("exact or normalized alias match")
        methods.append("alias")

    # 2. Semantic keyword hints
    hints = field_hints.get(canonical_field, [])
    matched_hints = [hint for hint in hints if hint in normalized]
    if matched_hints:
        score += min(0.6, 0.2 * len(matched_hints))
        reasons.append(f"matched keywords: {matched_hints}")
        methods.append("keyword")

    # 3. Value-based heuristics
    if canonical_field == "transaction_id" and looks_like_transaction_id(values):
        score += 0.35
        reasons.append("sample values look like transaction IDs")
        methods.append("value_pattern")

    if canonical_field == "transaction_date" and looks_like_date(values):
        score += 0.35
        reasons.append("sample values look like dates")
        methods.append("value_pattern")

    if canonical_field == "transaction_time" and looks_like_time(values):
        score += 0.35
        reasons.append("sample values look like times")
        methods.append("value_pattern")

    if canonical_field == "payment_method" and looks_like_payment_method(values):
        score += 0.40
        reasons.append("sample values look like payment methods")
        methods.append("value_pattern")

    if canonical_field in {"quantity"} and looks_numeric(series):
        score += 0.20
        reasons.append("column is mostly numeric")
        methods.append("dtype")

    if canonical_field in {
        "unit_price", "gross_sales", "discount_amount",
        "net_sales", "tax_amount", "cost_of_goods_sold", "gross_profit"
    } and looks_money_like(series):
        score += 0.20
        reasons.append("column looks monetary")
        methods.append("dtype")

    score = min(score, 1.0)
    method = "+".join(sorted(set(methods))) if methods else "none"
    return score, method, reasons


# ============================================================================
# CANDIDATE RESOLUTION
# ============================================================================

def get_dataset_fields(
    dataset_name: str,
    table_schemas: Dict[str, Dict[str, List[str]]]
) -> List[str]:
    """
    Return all canonical fields relevant to a dataset.
    """
    if dataset_name not in table_schemas:
        return []

    required = table_schemas[dataset_name].get("required", [])
    optional = table_schemas[dataset_name].get("optional", [])
    return list(dict.fromkeys(required + optional))


def infer_column_mapping(
    df: pd.DataFrame,
    dataset_name: str,
    column_aliases: Dict[str, List[str]],
    table_schemas: Dict[str, Dict[str, List[str]]],
    field_hints: Optional[Dict[str, List[str]]] = None,
    auto_accept_threshold: float = 0.90,
    review_threshold: float = 0.75,
) -> AutoMappingResult:
    """
    Infer mapping from raw dataframe columns to canonical columns.

    Rules:
    - score each raw column against all dataset-relevant canonical fields
    - accept high-confidence mappings
    - keep low-confidence candidates unmapped
    - prevent duplicate canonical assignments unless exact alias wins
    """
    field_hints = field_hints or DEFAULT_FIELD_HINTS
    alias_index = build_alias_index(column_aliases)
    candidate_fields = get_dataset_fields(dataset_name, table_schemas)

    accepted_mapping: Dict[str, str] = {}
    diagnostics: List[ColumnMappingDecision] = []

    # Track best candidate per canonical field to avoid collisions
    canonical_claims: Dict[str, Tuple[str, float]] = {}

    scored_rows: List[Tuple[str, str, float, str, List[str]]] = []

    for raw_col in df.columns:
        series = df[raw_col]

        best_field = None
        best_score = 0.0
        best_method = "none"
        best_reasons: List[str] = []

        for canonical_field in candidate_fields:
            score, method, reasons = score_column_candidate(
                raw_column=raw_col,
                series=series,
                canonical_field=canonical_field,
                alias_index=alias_index,
                field_hints=field_hints,
            )

            if score > best_score:
                best_field = canonical_field
                best_score = score
                best_method = method
                best_reasons = reasons

        if best_field is not None:
            scored_rows.append((raw_col, best_field, best_score, best_method, best_reasons))
        else:
            diagnostics.append(
                ColumnMappingDecision(
                    raw_column=raw_col,
                    normalized_column=normalize_column_name(raw_col),
                    canonical_column=None,
                    confidence=0.0,
                    accepted=False,
                    method="none",
                    reasons=["no suitable canonical field found"],
                )
            )

    # Resolve conflicts: best score wins for a canonical target
    for raw_col, best_field, best_score, best_method, best_reasons in scored_rows:
        if best_score < review_threshold:
            diagnostics.append(
                ColumnMappingDecision(
                    raw_column=raw_col,
                    normalized_column=normalize_column_name(raw_col),
                    canonical_column=None,
                    confidence=best_score,
                    accepted=False,
                    method=best_method,
                    reasons=best_reasons + ["confidence below threshold"],
                )
            )
            continue

        if best_field in canonical_claims:
            existing_raw, existing_score = canonical_claims[best_field]
            if best_score > existing_score:
                # replace old winner
                accepted_mapping.pop(existing_raw, None)
                accepted_mapping[raw_col] = best_field
                canonical_claims[best_field] = (raw_col, best_score)

                diagnostics.append(
                    ColumnMappingDecision(
                        raw_column=raw_col,
                        normalized_column=normalize_column_name(raw_col),
                        canonical_column=best_field,
                        confidence=best_score,
                        accepted=True,
                        method=best_method,
                        reasons=best_reasons + [f"won conflict against '{existing_raw}'"],
                    )
                )
            else:
                diagnostics.append(
                    ColumnMappingDecision(
                        raw_column=raw_col,
                        normalized_column=normalize_column_name(raw_col),
                        canonical_column=None,
                        confidence=best_score,
                        accepted=False,
                        method=best_method,
                        reasons=best_reasons + [f"lost conflict to '{existing_raw}'"],
                    )
                )
        else:
            accepted_mapping[raw_col] = best_field
            canonical_claims[best_field] = (raw_col, best_score)

            accepted = best_score >= auto_accept_threshold or best_score >= review_threshold
            diagnostics.append(
                ColumnMappingDecision(
                    raw_column=raw_col,
                    normalized_column=normalize_column_name(raw_col),
                    canonical_column=best_field,
                    confidence=best_score,
                    accepted=accepted,
                    method=best_method,
                    reasons=best_reasons,
                )
            )

    mapped_columns = set(accepted_mapping.values())
    required_fields = set(table_schemas.get(dataset_name, {}).get("required", []))
    missing_required_after_mapping = sorted(required_fields - mapped_columns)

    unmapped_columns = [
        d.raw_column for d in diagnostics if not d.accepted or d.canonical_column is None
    ]

    return AutoMappingResult(
        dataset_name=dataset_name,
        accepted_mapping=accepted_mapping,
        diagnostics=diagnostics,
        unmapped_columns=unmapped_columns,
        missing_required_after_mapping=missing_required_after_mapping,
    )


# ============================================================================
# APPLICATION HELPERS
# ============================================================================

def apply_column_mapping(df: pd.DataFrame, mapping_result: AutoMappingResult) -> pd.DataFrame:
    """
    Return a copy of df with accepted mappings applied.

    Only accepted raw->canonical mappings are renamed.
    """
    renamed_df = df.copy()
    renamed_df = renamed_df.rename(columns=mapping_result.accepted_mapping)
    return renamed_df


def mapping_result_to_dataframe(mapping_result: AutoMappingResult) -> pd.DataFrame:
    """
    Convert mapping diagnostics into a DataFrame for inspection/debugging.
    """
    rows = [asdict(d) for d in mapping_result.diagnostics]
    return pd.DataFrame(rows)


# ============================================================================
# OPTIONAL HIGH-LEVEL CONVENIENCE WRAPPER
# ============================================================================

def auto_map_dataframe(
    df: pd.DataFrame,
    dataset_name: str,
    column_aliases: Dict[str, List[str]],
    table_schemas: Dict[str, Dict[str, List[str]]],
    field_hints: Optional[Dict[str, List[str]]] = None,
    auto_accept_threshold: float = 0.90,
    review_threshold: float = 0.75,
) -> Tuple[pd.DataFrame, AutoMappingResult]:
    """
    High-level wrapper:
    1. infer mapping
    2. apply mapping
    3. return mapped dataframe + diagnostics
    """
    mapping_result = infer_column_mapping(
        df=df,
        dataset_name=dataset_name,
        column_aliases=column_aliases,
        table_schemas=table_schemas,
        field_hints=field_hints,
        auto_accept_threshold=auto_accept_threshold,
        review_threshold=review_threshold,
    )
    mapped_df = apply_column_mapping(df, mapping_result)
    return mapped_df, mapping_result