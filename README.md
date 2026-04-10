# Biz Metrics Retail Health Engine

Biz Metrics Retail Health Engine is a Python and Jupyter-based supermarket and big-store analytics system that transforms raw business data into actionable management intelligence.

It cleans and harmonizes retail datasets, measures sales and margin performance, evaluates inventory health, detects shrinkage and pricing risks, flags staff anomalies, scores overall business health, generates prioritized recommendations, and produces branded client-ready reports in HTML and PDF formats.

---

## Project Goal

The goal of this project is to help supermarkets, wholesalers, mini-markets, and large retail stores answer critical business questions such as:

- Where is the business making money?
- Where is profit leaking?
- Which products are dead stock or slow-moving?
- Which categories or branches are underperforming?
- Are there signs of shrinkage, pricing inconsistency, or cashier risk?
- What should management fix first?

This project is built for business diagnostics, retail health assessment, and client-facing reporting.

---

## Core Capabilities

### 1. Data Intake and Validation
- Loads raw retail files from the data directory
- Detects and validates expected datasets
- Maps messy source columns into standard business-friendly names
- Generates validation and profiling diagnostics

### 2. Cleaning and Harmonization
- Cleans sales, product, and inventory data
- Standardizes text, dates, numeric columns, and flags
- Supports `dd/mm/yyyy` export formatting
- Harmonizes sales and inventory data using product master references

### 3. Core Metrics Engine
- Sales overview and performance by category, branch, SKU, and brand
- Monthly sales trend analysis
- Basket metrics
- Inventory overview, stock cover, turnover, dead stock, and slow stock
- Margin overview and discount pressure analysis

### 4. Risk and Leakage Detection
- Shrinkage signals
- Suspicious stock adjustments
- Cashier anomaly indicators
- Refund pattern analysis
- Pricing variance and underpricing risk
- Stock variance analysis

### 5. Health Scoring and Recommendations
- Weighted retail health score
- Dimension-level business health scoring
- Risk labels
- Prioritized recommendations
- Executive summary generation

### 6. Reporting and Client Delivery
- KPI snapshot tables
- Narrative generation
- Charts for client reports
- Branded report payloads
- One-page diagnosis
- HTML report generation
- PDF report generation using HTML/CSS templates

---

## Project Structure

```text
biz_metrics_retail_engine/
├── assets/
│   └── report.css
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── schema_definitions.py
│   ├── business_thresholds.py
│   └── report_config.py
│
├── data/
│   ├── raw/
│   ├── cleaned/
│   ├── reference/
│   └── exports/
│
├── notebooks/
│   ├── 01_intake_validation.ipynb
│   ├── 02_clean_standardize.ipynb
│   ├── 03_build_retail_model.ipynb
│   ├── 04_sales_inventory_margin_engine.ipynb
│   ├── 05_risk_leakage_engine.ipynb
│   ├── 06_health_score_and_recommendations.ipynb
│   ├── 07_client_report.ipynb
│   ├── 08_pdf_ready_branded_report.ipynb
│   └── 09_generate_html_pdf_report.ipynb
│
├── outputs/
│   ├── diagnostics/
│   ├── tables/
│   ├── charts/
│   ├── reports/
│   └── scorecards/
│
├── src/
│   ├── __init__.py
│   ├── intake/
│   ├── cleaning/
│   ├── metrics/
│   ├── risk/
│   ├── scoring/
│   ├── recommendations/
│   ├── reporting/
│   └── utils/
│
├── templates/
│   └── report/
│       └── base.html
│
├── .gitignore
└── README.md
