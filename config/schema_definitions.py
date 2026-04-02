# config/schema_definitions.py

# ============================================================================
# CANONICAL SCHEMA DEFINITIONS
# These are the source of truth for what each logical dataset should contain.
# ============================================================================

TABLE_SCHEMAS = {
    "sales": {
        "required": [
            "transaction_id",
            "transaction_date",
            "product_name",
            "quantity",
            "unit_price",
            "net_sales",
        ],
        "optional": [
            "sku",
            "transaction_time",
            "branch_id",
            "cashier_id",
            "customer_id",
            "barcode",
            "category",
            "subcategory",
            "department",
            "brand",
            "gross_sales",
            "discount_amount",
            "tax_amount",
            "cost_of_goods_sold",
            "gross_profit",
            "payment_method",
            "promo_flag",
            "void_flag",
        ],
    },

    "products": {
        "required": [
            "sku",
            "product_name",
        ],
        "optional": [
            "barcode",
            "category",
            "subcategory",
            "department",
            "brand",
            "supplier_id",
            "standard_cost",
            "standard_price",
            "pack_size",
            "unit_of_measure",
            "reorder_level",
            "reorder_quantity",
            "shelf_life_days",
            "active_flag",
        ],
    },

    "inventory": {
        "required": [
            "snapshot_date",
            "sku",
            "closing_qty",
        ],
        "optional": [
            "branch_id",
            "opening_qty",
            "received_qty",
            "sold_qty",
            "returned_qty",
            "adjusted_qty",
            "damaged_qty",
            "expired_qty",
            "stock_value_cost",
            "stock_value_retail",
        ],
    },

    "purchases": {
        "required": [
            "supplier_id",
            "sku",
            "received_date",
            "qty_received",
            "unit_cost",
        ],
        "optional": [
            "grn_id",
            "po_id",
            "branch_id",
            "order_date",
            "qty_ordered",
            "total_cost",
            "damage_on_receipt_qty",
            "receipt_status",
        ],
    },

    "returns": {
        "required": [
            "return_id",
            "return_date",
            "sku",
            "qty_returned",
            "refund_amount",
        ],
        "optional": [
            "original_transaction_id",
            "branch_id",
            "cashier_id",
            "return_reason",
            "approval_by",
        ],
    },

    "promotions": {
        "required": [
            "promo_id",
            "sku",
            "promo_start",
            "promo_end",
        ],
        "optional": [
            "branch_id",
            "promo_type",
            "regular_price",
            "promo_price",
            "discount_pct",
            "campaign_name",
        ],
    },

    "suppliers": {
        "required": [
            "supplier_id",
            "supplier_name",
        ],
        "optional": [
            "lead_time_days",
            "payment_terms_days",
            "contact_name",
            "category_focus",
            "active_flag",
        ],
    },

    "branches": {
        "required": [
            "branch_id",
            "branch_name",
        ],
        "optional": [
            "region",
            "square_footage",
            "opening_date",
        ],
    },

    "staff": {
        "required": [
            "staff_id",
            "staff_name",
        ],
        "optional": [
            "role",
            "branch_id",
            "active_flag",
        ],
    },
}


# ============================================================================
# COLUMN ALIASES
# These are the first-pass explicit mappings from raw columns to canonical names.
# auto_mapper.py should use this first before heuristic inference.
# ============================================================================

COLUMN_ALIASES = {
    # -------------------------
    # SALES
    # -------------------------
    "transaction_id": [
        "transaction_id", "txn_id", "sale_id", "receipt_no", "invoice_no",
        "invoice id", "invoice number", "receipt number", "bill_no"
    ],
    "transaction_date": [
        "transaction_date", "date", "sale_date", "txn_date"
    ],
    "transaction_time": [
        "transaction_time", "time", "sale_time", "txn_time"
    ],
    "branch_id": [
        "branch_id", "store_id", "shop_id", "branch", "store", "outlet"
    ],
    "cashier_id": [
        "cashier_id", "staff_id", "user_id", "teller_id", "cashier"
    ],
    "customer_id": [
        "customer_id", "client_id", "member_id", "customer type"
    ],
    "sku": [
        "sku", "item_code", "product_code", "stock_code"
    ],
    "barcode": [
        "barcode", "bar_code", "ean"
    ],
    "product_name": [
        "product_name", "item_name", "description", "product", "product line"
    ],
    "category": [
        "category", "product_category", "department_name"
    ],
    "subcategory": [
        "subcategory", "sub_category"
    ],
    "department": [
        "department", "dept"
    ],
    "brand": [
        "brand"
    ],
    "quantity": [
        "quantity", "qty", "units_sold"
    ],
    "unit_price": [
        "unit_price", "selling_price", "price", "unit price"
    ],
    "gross_sales": [
        "gross_sales", "gross_amount", "sales_before_discount"
    ],
    "discount_amount": [
        "discount_amount", "discount", "discount_value"
    ],
    "net_sales": [
        "net_sales", "sales", "line_total", "amount", "total"
    ],
    "tax_amount": [
        "tax_amount", "vat", "tax", "tax 5%"
    ],
    "cost_of_goods_sold": [
        "cost_of_goods_sold", "cogs", "cost"
    ],
    "gross_profit": [
        "gross_profit", "profit", "gross income"
    ],
    "payment_method": [
        "payment_method", "payment_type", "tender_type", "payment"
    ],
    "promo_flag": [
        "promo_flag", "promotion_flag", "is_promo"
    ],
    "void_flag": [
        "void_flag", "is_void", "voided"
    ],

    # -------------------------
    # INVENTORY
    # -------------------------
    "snapshot_date": [
        "snapshot_date", "date", "stock_date"
    ],
    "opening_qty": [
        "opening_qty", "opening_stock"
    ],
    "received_qty": [
        "received_qty", "stock_received", "in_qty"
    ],
    "sold_qty": [
        "sold_qty", "stock_sold", "out_qty"
    ],
    "returned_qty": [
        "returned_qty", "stock_returned"
    ],
    "adjusted_qty": [
        "adjusted_qty", "adjustment_qty"
    ],
    "damaged_qty": [
        "damaged_qty", "damage_qty"
    ],
    "expired_qty": [
        "expired_qty", "expiry_qty"
    ],
    "closing_qty": [
        "closing_qty", "closing_stock", "stock_on_hand"
    ],
    "stock_value_cost": [
        "stock_value_cost", "inventory_value_cost"
    ],
    "stock_value_retail": [
        "stock_value_retail", "inventory_value_retail"
    ],

    # -------------------------
    # PURCHASES
    # -------------------------
    "supplier_id": [
        "supplier_id", "vendor_id"
    ],
    "supplier_name": [
        "supplier_name", "vendor_name"
    ],
    "order_date": [
        "order_date", "po_date"
    ],
    "received_date": [
        "received_date", "delivery_date", "grn_date"
    ],
    "qty_ordered": [
        "qty_ordered", "ordered_qty"
    ],
    "qty_received": [
        "qty_received", "received_qty"
    ],
    "unit_cost": [
        "unit_cost", "cost_price", "buying_price"
    ],
    "total_cost": [
        "total_cost", "purchase_value"
    ],
    "damage_on_receipt_qty": [
        "damage_on_receipt_qty", "damaged_on_delivery"
    ],
    "receipt_status": [
        "receipt_status", "delivery_status"
    ],

    # -------------------------
    # RETURNS
    # -------------------------
    "return_id": [
        "return_id", "refund_id"
    ],
    "return_date": [
        "return_date", "refund_date"
    ],
    "qty_returned": [
        "qty_returned", "returned_qty"
    ],
    "refund_amount": [
        "refund_amount", "refund_value"
    ],
    "return_reason": [
        "return_reason", "refund_reason"
    ],
    "approval_by": [
        "approval_by", "approved_by"
    ],

    # -------------------------
    # PROMOTIONS
    # -------------------------
    "promo_id": [
        "promo_id", "promotion_id"
    ],
    "promo_start": [
        "promo_start", "start_date"
    ],
    "promo_end": [
        "promo_end", "end_date"
    ],
    "promo_type": [
        "promo_type", "promotion_type"
    ],
    "regular_price": [
        "regular_price", "normal_price"
    ],
    "promo_price": [
        "promo_price", "offer_price"
    ],
    "discount_pct": [
        "discount_pct", "discount_percent"
    ],
    "campaign_name": [
        "campaign_name", "promo_name"
    ],

    # -------------------------
    # BRANCHES
    # -------------------------
    "branch_name": [
        "branch_name", "store_name", "shop_name"
    ],
    "region": [
        "region", "area"
    ],
    "square_footage": [
        "square_footage", "store_size"
    ],

    # -------------------------
    # STAFF
    # -------------------------
    "staff_id": [
        "staff_id", "employee_id"
    ],
    "staff_name": [
        "staff_name", "employee_name", "cashier_name"
    ],
    "role": [
        "role", "job_title"
    ],
    "active_flag": [
        "active_flag", "is_active"
    ],
}


# ============================================================================
# FIELD HINTS
# Used by auto_mapper.py when exact aliases do not fully solve the mapping.
# ============================================================================

FIELD_HINTS = {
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
# AUTOMAPPER CONFIG
# Controls how aggressive auto_mapper.py should be.
# ============================================================================

AUTO_MAP_CONFIG = {
    "auto_accept_threshold": 0.90,
    "review_threshold": 0.75,
}


# ============================================================================
# NUMERIC COLUMNS WE MAY COERCE
# ============================================================================

NUMERIC_COLUMNS = {
    "sales": [
        "quantity",
        "unit_price",
        "gross_sales",
        "discount_amount",
        "net_sales",
        "tax_amount",
        "cost_of_goods_sold",
        "gross_profit",
    ],
    "products": [
        "standard_cost",
        "standard_price",
        "reorder_level",
        "reorder_quantity",
        "shelf_life_days",
    ],
    "inventory": [
        "opening_qty",
        "received_qty",
        "sold_qty",
        "returned_qty",
        "adjusted_qty",
        "damaged_qty",
        "expired_qty",
        "closing_qty",
        "stock_value_cost",
        "stock_value_retail",
    ],
    "purchases": [
        "qty_ordered",
        "qty_received",
        "unit_cost",
        "total_cost",
        "damage_on_receipt_qty",
    ],
    "returns": [
        "qty_returned",
        "refund_amount",
    ],
}


# ============================================================================
# DATE COLUMNS BY TABLE
# ============================================================================

DATE_COLUMNS = {
    "sales": ["transaction_date"],
    "inventory": ["snapshot_date"],
    "purchases": ["order_date", "received_date"],
    "returns": ["return_date"],
    "promotions": ["promo_start", "promo_end"],
    "branches": ["opening_date"],
}