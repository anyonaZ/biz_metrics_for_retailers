# src/utils/dataset_flags.py

from typing import Dict


def available_dataset_flags(validated: Dict[str, dict]) -> dict:
    """
    return dataset availability flags for notebook/report logic
    """
    return {
        "has_sales": "sales" in validated,
        "has_products": "products" in validated,
        "has_inventory": "inventory" in validated,
        "has_purchases": "purchases" in validated,
        "has_returns": "returns" in validated,
        "has_promotions": "promotions" in validated,
        "has_suppliers": "suppliers" in validated,
        "has_branches": "branches" in validated,
        "has_staff": "staff" in validated,
    }