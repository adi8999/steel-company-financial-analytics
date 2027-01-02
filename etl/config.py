"""Centralized configuration for the layered Steel Company Warehouse ETL."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_WORKBOOK = REPO_ROOT / "data" / "raw" / "2-ALL REPORT.xlsx"
CLEAN_SQL_TABLES_DIR = REPO_ROOT / "data" / "processed" / "sql_tables"
WAREHOUSE_OUT_DIR = REPO_ROOT / "data" / "internal" / "warehouse"
SQLITE_WAREHOUSE_DB = WAREHOUSE_OUT_DIR / "steel_warehouse.db"

# Business constants — strictly Decimal (never float!)
VAT_RATE_PCT = Decimal("5.000000")
VAT_RATE_FRAC = Decimal("0.05")
USD_AED_PEG = Decimal("3.672500")
CONCENTRATION_WARN_PCT = Decimal("50.00")
RECON_TOL_AED = Decimal("0.05")
RECON_TOL_MT = Decimal("0.005")
PARTIAL_MONTH_YM = "2026-09"
PARTIAL_CUTOFF_DATE = "2026-09-15"
AGING_AS_OF_DATE = date(2026, 9, 15)


@dataclass(frozen=True)
class SheetSpec:
    excel_name: str
    stg_table: str
    expected_min_cols: int
    domain: str
    # Canonical raw Excel rows known to be subtotals/cancelled/copy-paste blocks
    subtotal_keywords: tuple[str, ...] = ("TOTAL", "SUBTOTAL", "GRAND TOTAL", "SUB TOTAL")


# Exact 10 confirmed worksheets in data/raw/2-ALL REPORT.xlsx
RAW_SHEETS: tuple[SheetSpec, ...] = (
    SheetSpec("PURCHASE",           "stg_purchase",           15, "Local Purchases (AED, 5% VAT)"),
    SheetSpec("CN PRIME",           "stg_cn_prime",           15, "Sales Credit Notes (5% VAT)"),
    SheetSpec("SALSE",              "stg_salse",              13, "Domestic Sales & Delivery Notes"),
    SheetSpec("CN PARTY",           "stg_cn_party",           15, "Purchase Credit Notes"),
    SheetSpec("Services",           "stg_services",           12, "Clearing / Slitting / Freight / CapEx"),
    SheetSpec("Expenses",           "stg_expenses",            6, "Operating Expenses (SG&A / Payroll)"),
    SheetSpec("Export",             "stg_export",             11, "KSA Overland Exports (0% VAT)"),
    SheetSpec("Import",             "stg_import",             14, "Overseas Mill Imports (USD -> AED Peg)"),
    SheetSpec("PAYMENT RECEIVABLE", "stg_payment_receivable", 11, "2025 Domestic AR & Receipts"),
    SheetSpec("PAYMENT PAYBLE",     "stg_payment_payable",    11, "2025 Domestic AP & PDCs"),
)

# Exact 18 normalized 3NF core tables (ordered parent-first for FK safety)
CORE_TABLES: tuple[str, ...] = (
    "dim_counterparties",
    "purchase_invoices",
    "purchase_lines",
    "purchase_credit_notes",
    "domestic_sales_documents",
    "domestic_sales_lines",
    "voided_sales_invoices",
    "sales_credit_notes",
    "export_invoices",
    "export_lines",
    "import_contracts",
    "import_shipments",
    "import_payments",
    "service_invoices",
    "service_lines",
    "operating_expenses",
    "receivables_2025",
    "payables_2025",
)

CORE_PK_COLUMNS: dict[str, str] = {
    "dim_counterparties": "party_id",
    "purchase_invoices": "purchase_invoice_id",
    "purchase_lines": "purchase_line_id",
    "purchase_credit_notes": "purchase_cn_line_id",
    "domestic_sales_documents": "document_no",
    "domestic_sales_lines": "sales_line_id",
    "voided_sales_invoices": "void_id",
    "sales_credit_notes": "sales_cn_line_id",
    "export_invoices": "export_inv_no",
    "export_lines": "export_line_id",
    "import_contracts": "contract_key",
    "import_shipments": "import_shipment_id",
    "import_payments": "import_payment_id",
    "service_invoices": "service_invoice_id",
    "service_lines": "service_line_id",
    "operating_expenses": "expense_id",
    "receivables_2025": "ar_line_id",
    "payables_2025": "ap_line_id",
}
