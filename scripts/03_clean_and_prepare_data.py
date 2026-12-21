"""
Phase 3 - Data Cleaning, Validation & Anonymization Pipeline
============================================================
Reads the untouched raw workbook (`data/raw/2-ALL REPORT.xlsx`), applies
documented, non-destructive cleaning and standardization rules, deterministically
anonymizes all confidential identifiers (customers, suppliers, employees, tax IDs,
cheque numbers, and bank wire references), validates cross-sheet relationships,
and writes clean analysis-ready datasets in BOTH CSV and Excel formats.

Public-safe outputs (`data/processed/`):
    dim_counterparties.csv
    clean_purchases.csv
    clean_purchase_credit_notes.csv
    clean_domestic_sales.csv
    clean_voided_sales_invoices.csv
    clean_sales_credit_notes.csv
    clean_exports.csv
    clean_import_shipments.csv
    clean_import_payments.csv
    clean_services.csv
    clean_expenses.csv
    clean_receivables_2025.csv
    clean_payables_2025.csv
    cleaning_audit_log.csv
    cleaned_steel_analytics.xlsx

Private gitignored lookup (`data/internal/`):
    pii_anonymization_map.csv

Run from the project root:
    python3 scripts/03_clean_and_prepare_data.py
"""

import datetime
import hashlib
import json
import re
import warnings
from pathlib import Path

import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# 1. Paths & Constants
# ---------------------------------------------------------------------------
RAW_FILE = Path("data/raw/2-ALL REPORT.xlsx")
EXPECTED_RAW_SHA256 = "27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0"

PROCESSED_DIR = Path("data/processed")
INTERNAL_DIR = Path("data/internal")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
INTERNAL_DIR.mkdir(parents=True, exist_ok=True)

USD_TO_AED_PEG = 3.6725

# Audit log collector: every modification, exclusion, or imputation is recorded here.
AUDIT_LOG: list[dict] = []


def log_action(sheet: str, rule_id: str, action: str, rows_affected: int, reason: str) -> None:
    AUDIT_LOG.append({
        "source_sheet": sheet,
        "rule_id": rule_id,
        "action": action,
        "rows_affected": rows_affected,
        "reason": reason,
    })


# ---------------------------------------------------------------------------
# 2. Text, Date, Emirate & Product Standardization Helpers
# ---------------------------------------------------------------------------
def clean_text(val) -> str:
    """Strip tabs, newlines, stray quotes, and collapse repeated spaces."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    s = str(val).replace('"', " ").replace("\t", " ").replace("\n", " ").replace("\r", " ")
    return re.sub(r"\s+", " ", s).strip()


def clean_doc_id(val) -> str:
    """Standardize invoice / contract / credit note identifiers."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    if isinstance(val, float) and val.is_integer():
        val = int(val)
    return re.sub(r"\s+", "", clean_text(val)).upper()


def parse_excel_date(val) -> datetime.date | None:
    """Convert Excel datetime objects or tab-polluted date strings ('9-Oct-25\\t') to datetime.date."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, datetime.datetime):
        return val.date()
    if isinstance(val, datetime.date):
        return val
    s = clean_text(val)
    if not s:
        return None
    for fmt in ("%d-%b-%y", "%d-%b-%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


EMIRATE_MAP = {
    "DUBAI": "Dubai",
    "SHARJAH": "Sharjah",
    "ABU DHABI": "Abu Dhabi",
    "UMM AL QUWAIN": "Umm Al Quwain",
    "AJMAN": "Ajman",
    "FUJAIRAH": "Fujairah",
    "RAS AL KHAIMAH": "Ras Al Khaimah",
}


def clean_emirate(val) -> str | None:
    s = clean_text(val).upper()
    return EMIRATE_MAP.get(s, s.title() if s else None)


def classify_steel_product(item_raw: str | None) -> str:
    """Group free-text steel descriptions into clean analytical product families."""
    s = clean_text(item_raw).upper()
    if not s:
        return "Unspecified (Invoice Summary)"
    if "TRANSPORT" in s or "HANDLING" in s:
        return "Transport & Handling Recharge"
    if "SAW BLADE" in s:
        return "Industrial Tooling (Saw Blade)"
    if "SCAFFOLDING" in s or "STANDARD " in s or "LEDGER " in s:
        return "Scaffolding & Painted Accessories"
    if "SEAMLESS PIPE" in s or "API 5L" in s or "SCH.40" in s:
        return "Seamless & Line Pipe"
    if "GI PIPE" in s or "MS TUBE" in s or "MS TUB" in s or "TUBE" in s:
        return "Tubes & Hollow Sections"
    if "BEAM" in s or s.startswith("UB ") or s.startswith("UC ") or s.startswith("EA ") or "IPE " in s:
        return "Structural Beams & Angles"
    if "CHEQ" in s or "CHECKRED" in s:
        return "Hot-Rolled Chequered Sheet"
    if "GI COIL" in s or "GI SLIT" in s or "GI  COIL" in s or "GI  SLIT" in s:
        return "Galvanized (GI) Coil & Slit"
    if "HR COIL" in s or "HR SLIT" in s or "HRSLIT" in s:
        return "Hot-Rolled (HR) Coil & Slit"
    if "PLATE" in s:
        return "Hot-Rolled Heavy Plate"
    if "MS SHEET" in s:
        return "Mild Steel (MS) Sheet"
    if "HR SHEET" in s or "HR  SHEET" in s or s.startswith("SHEET "):
        return "Hot-Rolled (HR) Sheet"
    return "Other Steel Product"


def clean_steel_grade(grade_raw: str | None, item_raw: str | None = None) -> str | None:
    """Standardize metallurgical / coating grade labels (e.g. SPHT-1 -> SPHT1)."""
    g = clean_text(grade_raw).upper().replace("SPHT-1", "SPHT1").replace("100 GSM", "100GSM")
    if g:
        return g
    # Rescue grade embedded inside item description on SALSE/Export where possible
    it = clean_text(item_raw).upper()
    for token in ("S355JR", "S275JR", "S355", "S275", "S235", "A36", "Q235", "SS400", "AGR50", "API 5L GR.B", "275GSM", "120 GSM", "100GSM", "100 GSM", "Z100"):
        if token in it:
            return token.replace(" ", "") if "GSM" in token else token
    return None


# ---------------------------------------------------------------------------
# 3. Canonical Counterparty Resolution & Deterministic PII Anonymization
# ---------------------------------------------------------------------------
# Load private counterparty spelling alias rules from gitignored `data/internal/`
# so zero real corporate names are ever committed to public source code.
ALIAS_RULES_FILE = INTERNAL_DIR / "party_alias_rules.json"
CANONICAL_PARTY_ALIASES: dict[str, str] = (
    json.loads(ALIAS_RULES_FILE.read_text(encoding="utf-8"))
    if ALIAS_RULES_FILE.exists()
    else {}
)
AUDIT_CONFIG_FILE = INTERNAL_DIR / "sensitive_audit_tokens.json"
FREIGHT_VENDOR_EXTRA_KEYWORDS: list[str] = (
    json.loads(AUDIT_CONFIG_FILE.read_text(encoding="utf-8")).get("freight_vendor_extra_keywords", [])
    if AUDIT_CONFIG_FILE.exists()
    else []
)


class Anonymizer:
    """
    Maintains deterministic 1-to-1 anonymized codes for counterparties, cheques,
    tax IDs, and internal batch tags, while recording the private mapping only
    to `data/internal/pii_anonymization_map.csv` (gitignored).
    """

    def __init__(self) -> None:
        self.party_to_id: dict[str, str] = {}
        self.party_meta: dict[str, dict] = {}
        self.cheque_to_id: dict[str, str] = {}
        self.tax_to_id: dict[str, str] = {}
        self.tag_to_id: dict[str, str] = {}
        self.doc_maps: dict[str, dict[str, str]] = {}

    def mask_doc(self, namespace: str, raw_key: str | None, prefix: str, width: int = 3) -> str | None:
        """Deterministically anonymize invoice, contract, PO, or voucher identifiers (Option A)."""
        if raw_key is None:
            return None
        key = clean_text(str(raw_key)).upper()
        if not key:
            return None
        ns = self.doc_maps.setdefault(namespace, {})
        if key not in ns:
            ns[key] = f"{prefix}_{len(ns) + 1:0{width}d}"
        return ns[key]

    def canonical_party(self, raw_name: str) -> str:
        cleaned = clean_text(raw_name).upper()
        return CANONICAL_PARTY_ALIASES.get(cleaned, cleaned)

    def register_party(self, raw_name: str, role: str, country: str = "UAE", emirate: str | None = None) -> str:
        canon = self.canonical_party(raw_name)
        if not canon:
            return ""
        if canon not in self.party_to_id:
            pid = f"PARTY_{len(self.party_to_id) + 1:03d}"
            self.party_to_id[canon] = pid
            self.party_meta[canon] = {
                "party_id": pid,
                "canonical_raw": canon,
                "raw_variants": set(),
                "roles": set(),
                "country": country,
                "emirates": set(),
            }
        meta = self.party_meta[canon]
        meta["raw_variants"].add(str(raw_name))
        meta["roles"].add(role)
        if country != "UAE":
            meta["country"] = country
        if emirate:
            meta["emirates"].add(emirate)
        return meta["party_id"]

    def mask_cheque(self, raw_cheque: str) -> str | None:
        s = clean_text(raw_cheque)
        if not s:
            return None
        # Strip leading comma and any '(AED-...)' amount note to isolate cheque digits
        m = re.search(r"0*\d{2,}", s.split("(")[0])
        key = m.group(0).lstrip("0") if m else s.upper()
        if key not in self.cheque_to_id:
            self.cheque_to_id[key] = f"CHQ_{len(self.cheque_to_id) + 1:03d}"
        return self.cheque_to_id[key]

    def mask_tax_id(self, raw_trn: str) -> str | None:
        s = clean_text(raw_trn).upper()
        if not s:
            return None
        if s not in self.tax_to_id:
            self.tax_to_id[s] = f"TAX_ID_{len(self.tax_to_id) + 1:02d}"
        return self.tax_to_id[s]

    def mask_deal_tag(self, raw_tag: str) -> str | None:
        s = clean_text(raw_tag).upper()
        if not s:
            return None
        if s not in self.tag_to_id:
            self.tag_to_id[s] = f"DEAL_TAG_{len(self.tag_to_id) + 1:02d}"
        return self.tag_to_id[s]

    def build_dimension_and_private_map(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        dim_rows, pii_rows = [], []
        for canon, m in sorted(self.party_meta.items(), key=lambda kv: kv[1]["party_id"]):
            roles = m["roles"]
            is_cust = "CUSTOMER" in roles or "EXPORT_CUSTOMER" in roles
            is_sup = "DOMESTIC_SUPPLIER" in roles
            is_mill = "OVERSEAS_MILL" in roles
            is_srv = "SERVICE_VENDOR" in roles
            is_exp = "EXPENSE_VENDOR" in roles
            is_dual = (is_cust and (is_sup or is_mill))

            if is_dual:
                primary = "Dual-Role Steel Trader (Customer & Supplier)"
            elif "EXPORT_CUSTOMER" in roles:
                primary = "Export Steel Customer (KSA)"
            elif is_cust:
                primary = "Domestic Steel Customer (UAE)"
            elif is_mill:
                primary = "Overseas Mill / Exporter"
            elif is_sup:
                primary = "Domestic Steel Supplier (UAE)"
            elif is_srv:
                primary = "Logistics, Slitting & Clearing Vendor"
            else:
                primary = "Administrative / Commission Counterparty"

            emirate = sorted(m["emirates"])[0] if m["emirates"] else None
            pid = m["party_id"]
            dim_rows.append({
                "party_id": pid,
                "party_display_name": f"{pid} ({primary.split(' (')[0]})",
                "primary_role": primary,
                "is_customer": is_cust,
                "is_domestic_supplier": is_sup,
                "is_overseas_supplier": is_mill,
                "is_service_vendor": is_srv,
                "is_expense_payee": is_exp,
                "is_dual_role_trader": is_dual,
                "country": m["country"],
                "uae_emirate": emirate,
                "raw_spelling_variants_merged": len(m["raw_variants"]),
            })
            pii_rows.append({
                "entity_type": "COUNTERPARTY",
                "anonymized_id": pid,
                "canonical_raw_value": canon,
                "raw_variants_count": len(m["raw_variants"]),
            })

        for k, v in self.cheque_to_id.items():
            pii_rows.append({"entity_type": "CHEQUE_NO", "anonymized_id": v, "canonical_raw_value": k, "raw_variants_count": 1})
        for k, v in self.tax_to_id.items():
            pii_rows.append({"entity_type": "TAX_ID", "anonymized_id": v, "canonical_raw_value": k, "raw_variants_count": 1})
        for k, v in self.tag_to_id.items():
            pii_rows.append({"entity_type": "DEAL_TAG", "anonymized_id": v, "canonical_raw_value": k, "raw_variants_count": 1})
        for ns_name, mapping in self.doc_maps.items():
            for k, v in mapping.items():
                pii_rows.append({"entity_type": f"DOC_{ns_name}", "anonymized_id": v, "canonical_raw_value": k, "raw_variants_count": 1})

        return pd.DataFrame(dim_rows), pd.DataFrame(pii_rows)


# ---------------------------------------------------------------------------
# 4. Main Cleaning Pipeline
# ---------------------------------------------------------------------------
def main() -> None:
    # Step 0: Prove the raw workbook has never been modified
    actual_hash = hashlib.sha256(RAW_FILE.read_bytes()).hexdigest()
    assert actual_hash == EXPECTED_RAW_SHA256, f"Raw file hash mismatch! {actual_hash}"
    print(f"[OK] Raw workbook integrity verified (SHA-256: {actual_hash[:16]}...)")

    wb_f = openpyxl.load_workbook(RAW_FILE, data_only=False)
    wb_v = openpyxl.load_workbook(RAW_FILE, data_only=True)
    anon = Anonymizer()

    # ==================================================================
    # SHEET 1: PURCHASE (`clean_purchases.csv`)
    # ==================================================================
    ws_v, ws_f = wb_v["PURCHASE"], wb_f["PURCHASE"]
    purchases = []
    # Exact individual weights from K10's merged formula '=7.54+8.482+7.905' @ AED 2,100/MT
    merged_inv239_split = {10: 7.540, 11: 8.482, 12: 7.905}

    subtotals_dropped = 0
    for r in range(2, ws_v.max_row + 1):
        sup_raw = ws_v[f"C{r}"].value
        if not sup_raw:
            if ws_v[f"M{r}"].value is not None:
                subtotals_dropped += 1
            continue

        emirate = clean_emirate(ws_v[f"D{r}"].value)
        pid = anon.register_party(sup_raw, "DOMESTIC_SUPPLIER", "UAE", emirate)
        raw_inv_no = clean_doc_id(ws_v[f"F{r}"].value)
        inv_no = anon.mask_doc("PUR_BILL", f"{pid}|{raw_inv_no}", "PUR_BILL", 3)
        raw_po_ref = clean_doc_id(ws_v[f"E{r}"].value) or None
        po_ref_anon = anon.mask_doc("PO_REF", raw_po_ref, "PO", 3) if raw_po_ref else None
        inv_date = parse_excel_date(ws_v[f"G{r}"].value)
        item_desc = clean_text(ws_v[f"H{r}"].value) or None
        grade = clean_steel_grade(ws_v[f"I{r}"].value, item_desc)
        qty_pcs = ws_v[f"J{r}"].value
        qty_pcs = int(round(float(qty_pcs))) if qty_pcs is not None else None

        if r in merged_inv239_split:
            qty_mt = merged_inv239_split[r]
            price_raw = 2100.0
            net_aed = round(qty_mt * price_raw, 2)
            vat_aed = round(net_aed * 0.05, 2)
            gross_aed = round(net_aed + vat_aed, 2)
            pricing_basis = "PER_MT"
            note = "Unmerged from K10:O12 using K10 formula '=7.54+8.482+7.905'"
        else:
            qty_mt = round(float(ws_v[f"K{r}"].value), 3) if ws_v[f"K{r}"].value is not None else None
            price_raw = round(float(ws_v[f"L{r}"].value), 2) if ws_v[f"L{r}"].value is not None else None
            net_aed = round(float(ws_v[f"M{r}"].value), 2)
            vat_aed = round(float(ws_v[f"N{r}"].value or 0.0), 2)
            gross_aed = round(float(ws_v[f"O{r}"].value), 2)
            m_formula = str(ws_f[f"M{r}"].value or "")
            if f"*J{r}" in m_formula or f"J{r}*" in m_formula:
                pricing_basis = "PER_PCS"
            elif f"*K{r}" in m_formula or f"K{r}*" in m_formula:
                pricing_basis = "PER_MT"
            else:
                pricing_basis = "INVOICE_LUMP_SUM"
            note = None

        purchases.append({
            "purchase_line_id": len(purchases) + 1,
            "source_excel_row": r,
            "supplier_party_id": pid,
            "supplier_emirate": emirate,
            "po_ref_no": po_ref_anon,
            "supplier_inv_no": inv_no,
            "inv_date": inv_date.isoformat(),
            "reporting_month": inv_date.strftime("%Y-%m-01"),
            "item_description": item_desc,
            "product_category": classify_steel_product(item_desc),
            "steel_grade": grade,
            "qty_pcs": qty_pcs,
            "qty_mt": qty_mt,
            "unit_price_raw_aed": price_raw,
            "pricing_basis": pricing_basis,
            "effective_price_per_mt_aed": round(net_aed / qty_mt, 2) if qty_mt and qty_mt > 0 else None,
            "net_amount_aed": net_aed,
            "vat_amount_aed": vat_aed,
            "gross_amount_aed": gross_aed,
            "vat_rate_pct": round((vat_aed / net_aed) * 100, 2) if net_aed else 0.0,
            "is_line_item_detail": item_desc is not None and qty_mt is not None,
            "cleaning_note": note,
        })

    df_purchases = pd.DataFrame(purchases)
    log_action("PURCHASE", "PUR-01", "Dropped embedded subtotal rows & unnamed Col Q scratchpad", subtotals_dropped, "Prevent double-counting section SUM rows and coil-return scratch notes in Q78:Q86")
    log_action("PURCHASE", "PUR-02", "Unmerged K10:O12 on multi-line supplier bill into 3 distinct line items", 3, "Recovered exact weights (7.540, 8.482, 7.905 MT) from K10 formula '=7.54+8.482+7.905' @ AED 2,100/MT")

    # ==================================================================
    # SHEET 4: CN PARTY (`clean_purchase_credit_notes.csv`)
    # ==================================================================
    ws_v = wb_v["CN PARTY"]
    pur_cns = []
    for r in range(2, ws_v.max_row + 1):
        sup_raw = ws_v[f"C{r}"].value
        if not sup_raw:
            continue
        emirate = clean_emirate(ws_v[f"D{r}"].value)
        pid = anon.register_party(sup_raw, "DOMESTIC_SUPPLIER", "UAE", emirate)
        raw_ref = clean_doc_id(ws_v[f"E{r}"].value)
        # Row 8 abbreviated ref maps to PARTY_001 Purchase Bill '5' (5-Jan-26, 22.242 MT GI Coil Z100 @ 2450)
        linked_raw = "5" if (r == 8 and raw_ref.endswith("/005")) else raw_ref
        linked_inv = anon.mask_doc("PUR_BILL", f"{pid}|{linked_raw}", "PUR_BILL", 3)
        cn_no_anon = anon.mask_doc("SUP_CN", f"{pid}|{clean_doc_id(ws_v[f'F{r}'].value)}", "SUP_CN", 3)
        inv_date = parse_excel_date(ws_v[f"G{r}"].value)
        item_desc = clean_text(ws_v[f"H{r}"].value)
        qty_mt = round(float(ws_v[f"K{r}"].value), 3)
        net_aed = round(float(ws_v[f"M{r}"].value), 2)
        vat_aed = round(float(ws_v[f"N{r}"].value), 2)
        gross_aed = round(float(ws_v[f"O{r}"].value), 2)

        pur_cns.append({
            "purchase_cn_line_id": len(pur_cns) + 1,
            "source_excel_row": r,
            "supplier_party_id": pid,
            "supplier_emirate": emirate,
            "credit_note_no": cn_no_anon,
            "raw_inv_ref": linked_inv,
            "linked_supplier_inv_no": linked_inv,
            "cn_date": inv_date.isoformat(),
            "reporting_month": inv_date.strftime("%Y-%m-01"),
            "item_description": item_desc,
            "product_category": classify_steel_product(item_desc),
            "steel_grade": clean_steel_grade(ws_v[f"I{r}"].value, item_desc),
            "qty_pcs": int(ws_v[f"J{r}"].value) if ws_v[f"J{r}"].value is not None else None,
            "qty_mt": qty_mt,
            "unit_price_per_mt_aed": round(float(ws_v[f"L{r}"].value), 2),
            "net_credit_aed": net_aed,
            "vat_credit_aed": vat_aed,
            "gross_credit_aed": gross_aed,
        })

    df_pur_cns = pd.DataFrame(pur_cns)
    log_action("CN PARTY", "CNP-01", "Excluded 4 subtotal rows (incl. buggy row 22 double-count) & normalized abbreviated invoice ref", 5, "Row 22 summed intermediate subtotals (181,312 vs true 94,846.55); aligned Row 8 ref to matching PARTY_001 bill")

    # ==================================================================
    # SHEET 3: SALSE (`clean_domestic_sales.csv` & `clean_voided_sales_invoices.csv`)
    # ==================================================================
    ws_v, ws_f = wb_v["SALSE"], wb_f["SALSE"]
    sales, voided = [], []
    for r in range(2, ws_v.max_row + 1):
        cust_raw = ws_v[f"C{r}"].value
        if not cust_raw:
            continue
        cust_clean = clean_text(cust_raw)
        raw_doc_no = clean_doc_id(ws_v[f"E{r}"].value)

        if cust_clean.upper() == "INV-CANCELLED":
            month_dt = parse_excel_date(ws_v[f"A{r}"].value)
            voided.append({
                "void_id": len(voided) + 1,
                "source_excel_row": r,
                "sales_inv_no": anon.mask_doc("SAL_VOID", raw_doc_no, "SAL_VOID", 3),
                "recorded_month": month_dt.strftime("%Y-%m-01") if month_dt else None,
                "status": "CANCELLED",
            })
            continue

        # Exact duplicate removal: Row 196 is an exact cell-for-cell copy of Row 194
        if r == 196:
            continue

        is_dn = "/DN/" in raw_doc_no
        doc_no = anon.mask_doc("SAL_DN", raw_doc_no, "SAL_DN", 3) if is_dn else anon.mask_doc("SAL_INV", raw_doc_no, "SAL_INV", 3)

        emirate = clean_emirate(ws_v[f"D{r}"].value)
        pid = anon.register_party(cust_raw, "CUSTOMER", "UAE", emirate)
        inv_date = parse_excel_date(ws_v[f"F{r}"].value)
        item_desc = clean_text(ws_v[f"G{r}"].value) or None
        grade = clean_steel_grade(None, item_desc)
        qty_pcs = int(round(float(ws_v[f"H{r}"].value))) if ws_v[f"H{r}"].value is not None else None
        qty_mt_raw = round(float(ws_v[f"I{r}"].value), 3) if ws_v[f"I{r}"].value is not None else None

        # Fix proven decimal weight typo on Row 32: 8 pcs of 2000x6000x12mm sheet = 9.040 MT (typed as 90.040 MT)
        if r == 32 and qty_mt_raw == 90.04:
            qty_mt_clean = 9.040
            anomaly_flag = "WEIGHT_DECIMAL_TYPO_CORRECTED_90.040_TO_9.040"
        else:
            qty_mt_clean = qty_mt_raw
            anomaly_flag = None

        # Flag Row 195 reused delivery note key (preserved for management audit)
        if r == 195:
            anomaly_flag = "SUSPECTED_DUPLICATE_DN_KEY_REUSED_SEE_ROW_193_AND_197"

        price_raw = round(float(ws_v[f"J{r}"].value), 2) if ws_v[f"J{r}"].value is not None else None
        net_aed = round(float(ws_v[f"K{r}"].value), 2)
        vat_aed = round(float(ws_v[f"L{r}"].value), 2)
        tot_cell = ws_v[f"M{r}"].value
        # Fix Row 80 where M80 contains ' ' instead of =L80+K80 (59,292.45)
        if tot_cell is None or isinstance(tot_cell, str):
            gross_aed = round(net_aed + vat_aed, 2)
            anomaly_flag = "RECONSTRUCTED_BLANK_TOTAL_AMOUNT_CELL_M80"
        else:
            gross_aed = round(float(tot_cell), 2)

        k_formula = str(ws_f[f"K{r}"].value or "")
        if f"*H{r}" in k_formula or f"H{r}*" in k_formula:
            pricing_basis = "PER_PCS"
        elif f"*I{r}" in k_formula or f"I{r}*" in k_formula:
            pricing_basis = "PER_MT"
        else:
            pricing_basis = "INVOICE_LUMP_SUM"

        raw_tag = clean_text(ws_v[f"O{r}"].value) or clean_text(ws_v[f"N{r}"].value)
        sales.append({
            "sales_line_id": len(sales) + 1,
            "source_excel_row": r,
            "document_no": doc_no,
            "document_type": "DELIVERY_NOTE" if is_dn else "TAX_INVOICE",
            "customer_party_id": pid,
            "customer_emirate": emirate,
            "inv_date": inv_date.isoformat(),
            "reporting_month": inv_date.strftime("%Y-%m-01"),
            "item_description": item_desc,
            "product_category": classify_steel_product(item_desc),
            "steel_grade": grade,
            "qty_pcs": qty_pcs,
            "qty_mt_raw": qty_mt_raw,
            "qty_mt_clean": qty_mt_clean,
            "unit_price_raw_aed": price_raw,
            "pricing_basis": pricing_basis,
            "effective_price_per_mt_aed": round(net_aed / qty_mt_clean, 2) if qty_mt_clean and qty_mt_clean > 0 else None,
            "net_amount_aed": net_aed,
            "vat_amount_aed": vat_aed,
            "gross_amount_aed": gross_aed,
            "deal_batch_tag": anon.mask_deal_tag(raw_tag),
            "is_suspected_duplicate_key": (r == 195),
            "anomaly_flag": anomaly_flag,
        })

    df_sales = pd.DataFrame(sales)
    df_voided = pd.DataFrame(voided)
    log_action("SALSE", "SAL-01", "Separated 15 INV-CANCELLED rows into clean_voided_sales_invoices.csv", 15, "Prevent zero-value voided invoices from distorting active order counts and AOV")
    log_action("SALSE", "SAL-02", "Removed exact cell-for-cell duplicate Row 196 (AED 56,105.24 net)", 1, "Identical across all columns to Row 194; preserved Row 195 (reused DN key) with explicit flag for audit")
    log_action("SALSE", "SAL-03", "Reconstructed missing TOTAL AMOUNT in cell M80 (' ' -> AED 59,292.45)", 1, "Cell M80 contained a space instead of =K80+L80 (56,469.00 + 2,823.45)")
    log_action("SALSE", "SAL-04", "Corrected Row 32 decimal weight typo (qty_mt_raw=90.040 -> qty_mt_clean=9.040 MT)", 1, "8 pcs of 2000x6000x12mm sheet weigh 9.040 MT (1.130 MT/pc per Row 35), not 90.040 MT")

    # ==================================================================
    # SHEET 2: CN PRIME (`clean_sales_credit_notes.csv`)
    # ==================================================================
    ws_v = wb_v["CN PRIME"]
    sales_cns = []
    for r in range(2, ws_v.max_row + 1):
        cust_raw = ws_v[f"C{r}"].value
        if not cust_raw:
            continue
        emirate = clean_emirate(ws_v[f"D{r}"].value)
        pid = anon.register_party(cust_raw, "CUSTOMER", "UAE", emirate)
        raw_ref = clean_doc_id(ws_v[f"E{r}"].value)
        # Normalize missing slash separator before deterministic Option A lookup
        norm_ref = re.sub(r"^([A-Z]{4})(\d{4})INV(\d+)$", r"\1/\2/INV/\3", raw_ref)
        linked_sales_anon = anon.mask_doc("SAL_INV", norm_ref, "SAL_INV", 3)
        cn_no_anon = anon.mask_doc("SAL_CN", clean_doc_id(ws_v[f"F{r}"].value), "SAL_CN", 3)
        cn_date = parse_excel_date(ws_v[f"G{r}"].value)
        item_desc = clean_text(ws_v[f"H{r}"].value)
        net_aed = round(float(ws_v[f"M{r}"].value), 2)
        vat_aed = round(float(ws_v[f"N{r}"].value), 2)
        gross_aed = round(float(ws_v[f"O{r}"].value), 2)

        sales_cns.append({
            "sales_cn_line_id": len(sales_cns) + 1,
            "source_excel_row": r,
            "credit_note_no": cn_no_anon,
            "linked_sales_inv_no": linked_sales_anon,
            "customer_party_id": pid,
            "customer_emirate": emirate,
            "cn_date": cn_date.isoformat(),
            "reporting_month": cn_date.strftime("%Y-%m-01"),
            "item_description": item_desc,
            "product_category": classify_steel_product(item_desc),
            "steel_grade": clean_steel_grade(ws_v[f"I{r}"].value, item_desc),
            "qty_pcs": int(ws_v[f"J{r}"].value),
            "unit_price_per_pcs_aed": round(float(ws_v[f"L{r}"].value), 2),
            "net_credit_aed": net_aed,
            "vat_credit_aed": vat_aed,
            "gross_credit_aed": gross_aed,
        })

    df_sales_cns = pd.DataFrame(sales_cns)
    log_action("CN PRIME", "CNPR-01", "Normalized missing-slash sales invoice ref & dropped 10 subtotal/placeholder rows", 1, "Restored 100% foreign-key referential integrity to clean_domestic_sales.document_no")

    # ==================================================================
    # SHEET 7: Export (`clean_exports.csv`)
    # ==================================================================
    ws_v = wb_v["Export"]
    exports = []
    # Proven copy-down weight typos where clerk copied QTY MT from row above while typing correct NET AMOUNT (@ 1975 or 2046.996/MT)
    export_mt_corrections = {
        142: (8.040, "COPY_DOWN_WEIGHT_TYPO_3.563_CORRECTED_TO_8.040_MT_AT_1975_AED_MT"),
        158: (5.692, "COPY_DOWN_WEIGHT_TYPO_19.176_CORRECTED_TO_5.692_MT_FOR_2_PCS_15MM"),
        172: (7.062, "COPY_DOWN_WEIGHT_TYPO_10.246_CORRECTED_TO_7.062_MT_FOR_26_PCS_11.6MM"),
        201: (9.164, "COPY_DOWN_WEIGHT_TYPO_3.659_CORRECTED_TO_9.164_MT_FOR_20_PCS_19.6MM"),
    }
    text_dates_parsed = 0
    for r in range(2, ws_v.max_row + 1):
        cust_raw = ws_v[f"C{r}"].value
        if not cust_raw:
            continue
        pid = anon.register_party(cust_raw, "EXPORT_CUSTOMER", "Saudi Arabia", None)
        raw_dt = ws_v[f"G{r}"].value
        if isinstance(raw_dt, str):
            text_dates_parsed += 1
        inv_date = parse_excel_date(raw_dt)
        item_desc = clean_text(ws_v[f"H{r}"].value)
        qty_pcs = int(round(float(ws_v[f"I{r}"].value)))
        qty_mt_raw = round(float(ws_v[f"J{r}"].value), 3)
        net_aed = round(float(ws_v[f"K{r}"].value), 2)

        if r in export_mt_corrections:
            qty_mt_clean, flag = export_mt_corrections[r]
        else:
            qty_mt_clean, flag = qty_mt_raw, None

        exports.append({
            "export_line_id": len(exports) + 1,
            "source_excel_row": r,
            "export_inv_no": anon.mask_doc("EXP_INV", clean_doc_id(ws_v[f"F{r}"].value), "EXP_INV", 3),
            "customer_party_id": pid,
            "destination_country": "Saudi Arabia",
            "destination_city": clean_text(ws_v[f"D{r}"].value).title(),
            "customer_tax_token": anon.mask_tax_id(ws_v[f"E{r}"].value),
            "inv_date": inv_date.isoformat(),
            "reporting_month": inv_date.strftime("%Y-%m-01"),
            "item_description": item_desc,
            "product_category": classify_steel_product(item_desc),
            "steel_grade": clean_steel_grade(None, item_desc),
            "qty_pcs": qty_pcs,
            "qty_mt_raw": qty_mt_raw,
            "qty_mt_clean": qty_mt_clean,
            "effective_price_per_mt_aed": round(net_aed / qty_mt_clean, 2),
            "net_amount_aed": net_aed,
            "vat_amount_aed": 0.0,
            "gross_amount_aed": net_aed,
            "anomaly_flag": flag,
        })

    df_exports = pd.DataFrame(exports)
    log_action("Export", "EXP-01", "Eliminated 5 subtotal rows incl. K346 100% double-count (AED 13.63M -> AED 6.81M)", 5, "K346 summed intermediate subtotals (rows 13, 71, 275); retained 8 verified multi-truck bundle pairs")
    log_action("Export", "EXP-02", "Parsed 53 tab-polluted October 2025 text dates to ISO YYYY-MM-DD", text_dates_parsed, "Trailing '\\t' characters caused Excel to store dates as strings")
    log_action("Export", "EXP-03", "Corrected 4 copy-down QTY MT outliers in qty_mt_clean (raw preserved)", 4, "Rows 142, 158, 172, 201 had copied weight from row above while billing accurate NET AMOUNT")

    # ==================================================================
    # SHEET 8: Import (`clean_import_shipments.csv` & `clean_import_payments.csv`)
    # ==================================================================
    ws_v, ws_f = wb_v["Import"], wb_f["Import"]
    imp_shipments, imp_payments = [], []
    cur_block = {}
    for r in range(2, ws_v.max_row + 1):
        if ws_v[f"B{r}"].value:
            origin = clean_text(ws_v[f"C{r}"].value).title()
            pid = anon.register_party(ws_v[f"B{r}"].value, "OVERSEAS_MILL", origin, None)
            c_no_raw = clean_doc_id(ws_v[f"E{r}"].value) or f"SPOT_ORDER_ROW_{r}"
            c_no = anon.mask_doc("IMP_CNT", c_no_raw, "IMP_CNT", 2)
            c_dt_raw = parse_excel_date(ws_v[f"F{r}"].value)
            # Fix Row 19 contract date typo (month/day inversion: 4-Nov-25 -> 4-Jun-25, prior to Jun-25 advance)
            c_dt_clean = datetime.date(2025, 6, 4) if (r == 19 and c_dt_raw == datetime.date(2025, 11, 4)) else c_dt_raw
            cur_block = {
                "supplier_party_id": pid,
                "origin_country": origin,
                "item_family": clean_text(ws_v[f"D{r}"].value),
                "contract_key": c_no,
                "contract_date_raw": c_dt_raw.isoformat() if c_dt_raw else None,
                "contract_date_clean": c_dt_clean.isoformat() if c_dt_clean else None,
            }

        if ws_v[f"G{r}"].value:
            raw_mill_inv = clean_doc_id(ws_v[f"G{r}"].value)
            inv_no = anon.mask_doc("MILL_INV", raw_mill_inv, "MILL_INV", 2)
            inv_date = parse_excel_date(ws_v[f"H{r}"].value)
            rec_date = parse_excel_date(ws_v[f"O{r}"].value)
            qty_mt = round(float(ws_v[f"I{r}"].value), 3) if ws_v[f"I{r}"].value is not None else None
            usd_val = round(float(ws_v[f"J{r}"].value), 2)
            raw_status = clean_text(ws_v[f"N{r}"].value).upper()
            cargo_status = "RECEIVED" if (raw_status == "RECEIVED" or rec_date is not None) else "OPEN_OR_IN_TRANSIT"
            disp = clean_text(ws_v[f"P{r}"].value).upper() or ("OPEN_ORDER" if cargo_status != "RECEIVED" else "RECEIVED_UNSPECIFIED")

            imp_shipments.append({
                "import_shipment_id": len(imp_shipments) + 1,
                "source_excel_row": r,
                "contract_key": cur_block["contract_key"],
                "contract_date": cur_block["contract_date_clean"],
                "supplier_party_id": cur_block["supplier_party_id"],
                "origin_country": cur_block["origin_country"],
                "mill_inv_no": inv_no,
                "inv_date": inv_date.isoformat(),
                "reporting_month": inv_date.strftime("%Y-%m-01"),
                "item_description": cur_block["item_family"],
                "product_category": classify_steel_product(cur_block["item_family"]),
                "qty_mt": qty_mt,
                "unit_price_per_mt_usd": round(usd_val / qty_mt, 2) if qty_mt else None,
                "inv_value_usd": usd_val,
                "inv_value_aed_peg": round(usd_val * USD_TO_AED_PEG, 2),
                "cargo_status": cargo_status,
                "received_date": rec_date.isoformat() if rec_date else None,
                "stock_disposition_tag": disp,
                "cleaning_note": "Corrected contract_date 2025-11-04 -> 2025-06-04 per contract code & advance date" if r == 19 else None,
            })

        k_formula = ws_f[f"K{r}"].value
        if k_formula is not None and not (isinstance(k_formula, str) and k_formula.startswith("=")):
            pay_usd = round(float(ws_v[f"K{r}"].value), 2)
            pay_dt = parse_excel_date(ws_v[f"L{r}"].value)
            tranche = clean_text(ws_v[f"M{r}"].value).upper() or "BALANCE_SETTLEMENT"
            imp_payments.append({
                "import_payment_id": len(imp_payments) + 1,
                "source_excel_row": r,
                "contract_key": cur_block["contract_key"],
                "supplier_party_id": cur_block["supplier_party_id"],
                "payment_date": pay_dt.isoformat(),
                "reporting_month": pay_dt.strftime("%Y-%m-01"),
                "payment_type": tranche,
                "payment_usd": pay_usd,
                "payment_aed_peg": round(pay_usd * USD_TO_AED_PEG, 2),
            })

    df_imp_shipments = pd.DataFrame(imp_shipments)
    df_imp_payments = pd.DataFrame(imp_payments)
    log_action("Import", "IMP-01", "Normalized two-tables-in-one layout into 17 shipments + 36 USD payment instalments", 53, "Filled down multi-shipment contract headers (rows 23-25, 36-37) and dropped 14 subtotal/shifted-formula rows (incl. buggy rows 57 & 67)")
    log_action("Import", "IMP-02", "Corrected Row 19 CONTRACT DATE month/day inversion (2025-11-04 -> 2025-06-04)", 1, "Contract code ends in 20250604 and advance wire occurred 2025-06-16 prior to 2025-08-25 invoice")

    # ==================================================================
    # SHEET 5: Services (`clean_services.csv`)
    # ==================================================================
    ws_v = wb_v["Services"]
    services = []
    for r in range(2, ws_v.max_row + 1):
        sup_raw = ws_v[f"C{r}"].value
        if not sup_raw:
            continue
        emirate = clean_emirate(ws_v[f"D{r}"].value)
        pid = anon.register_party(sup_raw, "SERVICE_VENDOR", "UAE", emirate)
        raw_srv_inv = clean_doc_id(ws_v[f"E{r}"].value)
        inv_no = anon.mask_doc("SRV_BILL", f"{pid}|{raw_srv_inv}", "SRV_BILL", 3)
        inv_date = parse_excel_date(ws_v[f"F{r}"].value)
        net_aed = round(float(ws_v[f"I{r}"].value), 2)
        vat_aed = round(float(ws_v[f"J{r}"].value or 0.0), 2)  # Row 48 blank -> 0.0
        gross_aed = round(float(ws_v[f"K{r}"].value), 2)
        rem_l = clean_text(ws_v[f"L{r}"].value)
        rem_m = clean_text(ws_v[f"M{r}"].value)

        m_comm = re.search(r"COMMISSION\s+PAID\s+([\d,]+(?:\.\d+)?)", rem_l.upper())
        comm_val = float(m_comm.group(1).replace(",", "")) if m_comm else 0.0

        opex_net = passthrough_base = capex_net = 0.0
        note = None
        if net_aed > 100_000 and comm_val > 0:
            svc_cat = "Customs/VAT Clearing Commission"
            accounting_class = "OPEX_AND_PASSTHROUGH_CLEARING"
            opex_net = round(comm_val, 2)
            passthrough_base = round(net_aed - comm_val, 2)
            note = "Separated ~1.72% clearing commission from pass-through cargo valuation principal"
        elif "NEW 6 TON PICKUP" in rem_l.upper():
            svc_cat = "Vehicle Purchase (6-Ton Pickup)"
            accounting_class = "CAPEX_FIXED_ASSET"
            capex_net = net_aed
            note = "Reclassified fixed-asset vehicle purchase out of Operating Expenses"
        elif "DUTY AMOUNT" in rem_l.upper():
            svc_cat = "Import Customs Duty"
            accounting_class = "DIRECT_LOGISTICS_OPEX"
            opex_net = net_aed
        else:
            if r == 106 and comm_val > 0:
                note = "Ignored stray copy-pasted 'COMMISSION PAID 14,583.45' remark on AED 87.22 service bill"
            combined = f"{rem_l} {rem_m}".upper()
            if "SLIT" in combined:
                svc_cat = "Coil Slitting & Processing"
            elif "GATE PASS" in combined or "GAE PASS" in combined or "TOLL" in combined:
                svc_cat = "Port Gate Pass & Road Tolls"
            elif "CLEARANCE" in combined or "CUSTOM" in combined or "302-" in combined or "101-" in combined:
                svc_cat = "Port & Customs Clearance"
            elif "LOADING" in combined or "STORAGE" in combined:
                svc_cat = "Warehouse Loading & Storage"
            elif "RIYADH" in combined:
                svc_cat = "Cross-Border Export Freight (Riyadh)"
            elif ws_v[f"B{r}"].value == "TRANSPORT" or any(k in clean_text(sup_raw).upper() for k in ["TRUCK", "TRANSPORT", "TRANSORT", "TRASNPORT", "CARGO", "LOGISTIC", "SHIPPING", *FREIGHT_VENDOR_EXTRA_KEYWORDS]):
                svc_cat = "Domestic & Port Freight"
            else:
                svc_cat = "Service Center Handling & Processing"
            accounting_class = "DIRECT_LOGISTICS_OPEX"
            opex_net = net_aed

        raw_ref_g = clean_text(ws_v[f"G{r}"].value)
        clean_ref_g = anon.mask_doc("DOC_REF", raw_ref_g, "DOC_REF", 3) if raw_ref_g else None

        services.append({
            "service_line_id": len(services) + 1,
            "source_excel_row": r,
            "vendor_party_id": pid,
            "vendor_emirate": emirate,
            "service_inv_no": inv_no,
            "inv_date": inv_date.isoformat(),
            "reporting_month": inv_date.strftime("%Y-%m-01"),
            "linked_doc_ref": clean_ref_g,
            "service_category": svc_cat,
            "accounting_treatment": accounting_class,
            "raw_net_amount_aed": net_aed,
            "opex_net_aed": opex_net,
            "passthrough_cargo_base_aed": passthrough_base,
            "capex_net_aed": capex_net,
            "vat_amount_aed": vat_aed,
            "raw_gross_amount_aed": gross_aed,
            "cleaning_note": note,
        })

    df_services = pd.DataFrame(services)
    log_action("Services", "SRV-01", "Split 5 clearing bills into AED 36,405.44 commission OpEx vs AED 2,088,782.43 pass-through cargo base", 5, "Reconciled with PURCHASE Row 51 & PAYMENT PAYBLE Row 70 to prevent AED 2.09M OpEx overstatement")
    log_action("Services", "SRV-02", "Reclassified Row 117 (AED 133,500 'NEW 6 TON PICKUP') as CAPEX_FIXED_ASSET", 1, "Fixed-asset vehicle purchase must not inflate period operating expenses")

    # ==================================================================
    # SHEET 6: Expenses (`clean_expenses.csv`)
    # ==================================================================
    ws_v = wb_v["Expenses"]
    expenses = []
    emp_tokens: dict[str, str] = {}
    agent_tokens: dict[str, str] = {}

    for r in range(2, ws_v.max_row + 1):
        paid_raw = ws_v[f"B{r}"].value
        if not paid_raw:
            continue

        # Row 58 (17-Apr-26, IN26016, AED 1,000, PENDING) is the unpaid accrual of Row 63 (15-May-26, IN26016, AED 1,000, CASH DEPOSIT)
        if r == 58:
            continue

        paid_s = clean_text(paid_raw).upper()
        rem_g = clean_text(ws_v[f"G{r}"].value).upper()
        rem_h = clean_text(ws_v[f"H{r}"].value).upper()
        inv_raw = clean_doc_id(ws_v[f"C{r}"].value)
        inv_date = parse_excel_date(ws_v[f"D{r}"].value)
        pay_date = parse_excel_date(ws_v[f"F{r}"].value)
        amount = round(float(ws_v[f"E{r}"].value), 2)
        note = None

        # Fix Row 63 merged accrual/settlement dates
        if r == 63:
            pay_date = inv_date               # Settled 2026-05-15
            inv_date = datetime.date(2026, 4, 17)  # Accrued 2026-04-17 (Row 58)
            note = "Merged Row 58 PENDING accrual (2026-04-17) with Row 63 CASH DEPOSIT settlement (2026-05-15)"

        # Fix Row 59 MAR-26 salary where INV DATE was typed as 11-Apr-26 while PAYMENT DATE was 11-Mar-26
        if r == 59 and inv_date == datetime.date(2026, 4, 11) and pay_date == datetime.date(2026, 3, 11):
            inv_date = datetime.date(2026, 3, 11)
            note = "Corrected MAR-26 salary INV DATE month typo (2026-04-11 -> 2026-03-11)"

        # Classify category & anonymize PII (Option A: Payroll aggregated + all voucher IDs tokenized)
        if "SALARY" in paid_s:
            cat = "Payroll & Salaries"
            payee_id = "PAYROLL_POOL"
        elif "VISA" in paid_s or "VISA" in rem_g:
            cat = "Employee Visa & Immigration"
            payee_id = "GOVT_VISA_SERVICES"
        elif "COMMISION" in rem_h:
            cat = "Sales Commissions"
            if "STEEL" in paid_s:
                payee_id = anon.register_party(paid_raw, "EXPENSE_VENDOR", "UAE", None)
            else:
                if paid_s not in agent_tokens:
                    agent_tokens[paid_s] = f"COMMISSION_AGENT_{len(agent_tokens) + 1:02d}"
                payee_id = agent_tokens[paid_s]
        elif "TYPING" in paid_s:
            cat = "PRO & Typing Fees"
            payee_id = anon.register_party(paid_raw, "EXPENSE_VENDOR", "UAE", None)
        elif "LICENSE" in paid_s:
            cat = "Trade License & Regulatory"
            payee_id = "GOVT_ECONOMIC_DEPT"
        elif "ACCOUNTING" in paid_s:
            cat = "Accounting & Audit Fees"
            payee_id = anon.register_party(paid_raw, "EXPENSE_VENDOR", "UAE", None)
        else:
            cat = "Other Administrative"
            payee_id = anon.register_party(paid_raw, "EXPENSE_VENDOR", "UAE", None)

        if cat == "Payroll & Salaries":
            voucher_no = None
        elif cat == "Sales Commissions":
            voucher_no = anon.mask_doc("COMM_VCH", f"{payee_id}|{inv_raw or r}", "COMM_VCH", 2)
        else:
            voucher_no = anon.mask_doc("EXP_VCH", f"{cat}|{inv_raw}", "EXP_VCH", 3) if inv_raw else None

        if "WPS" in rem_g or inv_raw == "WPS":
            pay_method, pay_status = "WPS Bank Payroll", "PAID"
        elif "TT-" in rem_g:
            pay_method, pay_status = "Bank Wire (TT)", "PAID"
        elif "CHEQ" in rem_g:
            pay_method, pay_status = "Cheque", "PAID"
        elif "CASH" in rem_g or inv_raw == "CASH":
            pay_method, pay_status = "Cash", "PAID"
        elif "PENDING" in rem_g:
            pay_method, pay_status = "Unpaid / Pending", "PENDING"
        else:
            pay_method, pay_status = "Other", "PAID"

        if pay_status == "PAID" and pay_date is None:
            pay_date = inv_date

        expenses.append({
            "expense_id": len(expenses) + 1,
            "source_sr_no": int(ws_v[f"A{r}"].value),
            "source_excel_row": r,
            "expense_category": cat,
            "payee_anonymized_id": payee_id,
            "voucher_no": voucher_no,
            "expense_date": inv_date.isoformat(),
            "reporting_month": inv_date.strftime("%Y-%m-01"),
            "payment_date": pay_date.isoformat() if pay_date else None,
            "payment_method": pay_method,
            "payment_status": pay_status,
            "amount_aed": amount,
            "is_suspected_duplicate_key": r in (20, 21),
            "cleaning_note": note,
        })

    df_expenses = pd.DataFrame(expenses)
    log_action("Expenses", "EXPN-01", "Deduplicated duplicate accounting accrual (merged Row 58 PENDING accrual into Row 63 settlement)", 1, "Prevented AED 1,000 double-counting; flagged Rows 20-21 (same receipt no on 29-Sep & 30-Sep) for review")
    log_action("Expenses", "EXPN-02", "Anonymized all employee names/salaries, agent names, cheque numbers & bank TT IDs", 63, "Applied Option A payroll pool privacy & redacted banking references")

    # ==================================================================
    # SHEET 9: PAYMENT RECEIVABLE (`clean_receivables_2025.csv`)
    # ==================================================================
    ws_v = wb_v["PAYMENT RECEIVABLE"]
    ar_rows = []
    prev_terms = 0
    prev_due = None
    # Process ONLY Table1 rows (2..42); rows 58..120 are an accidental duplicate copy-paste block
    for r in range(2, 43):
        buyer_raw = ws_v[f"A{r}"].value
        if not buyer_raw:
            continue
        pid = anon.register_party(buyer_raw, "CUSTOMER", "UAE", None)
        inv_no = anon.mask_doc("SAL_INV", clean_doc_id(ws_v[f"B{r}"].value), "SAL_INV", 3)
        inv_date = parse_excel_date(ws_v[f"C{r}"].value)
        terms_val = ws_v[f"D{r}"].value
        terms = int(terms_val) if terms_val is not None else prev_terms
        due_dt = parse_excel_date(ws_v[f"E{r}"].value) or (inv_date + datetime.timedelta(days=terms))
        prev_terms, prev_due = terms, due_dt

        inv_amt = round(float(ws_v[f"F{r}"].value or 0.0), 2)
        rec_amt = round(float(ws_v[f"G{r}"].value or 0.0), 2)
        raw_date_col = ws_v[f"I{r}"].value
        raw_cheq_col = ws_v[f"J{r}"].value
        raw_status = int(ws_v[f"K{r}"].value or 0)
        note = None

        # Rescue misplaced dates in CHEQ NO/TT column J on rows 21-23
        if isinstance(raw_cheq_col, (datetime.datetime, datetime.date)):
            rec_date = parse_excel_date(raw_cheq_col)
            cheque_token = None
            col_note = "RESCUED_DATE_FROM_CHEQ_COL"
            note = "Moved receipt date from CHEQ NO/TT (Col J) to receipt_date"
        else:
            rec_date = parse_excel_date(raw_date_col)
            cheque_token = anon.mask_cheque(raw_cheq_col)
            col_note = clean_text(raw_date_col).upper() if rec_date is None else None

        # Fix New-Year typo: '2025-01-15' on Nov/Dec 2025 invoices (rows 25, 28, 29, 30) -> '2026-01-15'
        if rec_date and rec_date < inv_date and rec_date.year == 2025 and inv_date.month in (11, 12):
            rec_date = datetime.date(2026, rec_date.month, rec_date.day)
            note = "Corrected New-Year receipt date typo (2025-01-15 -> 2026-01-15)"

        # Transparent settlement classification reconciling cash posted vs STATUS flag
        if rec_amt > 0:
            reconciled_status = "COLLECTED_POSTED"
        elif raw_status == 1 and (cheque_token is not None or col_note == "RECEIVED"):
            reconciled_status = "MARKED_PAID_UNPOSTED_AMOUNT"
        elif col_note == "CHEQUE IN HAND":
            reconciled_status = "PDC_CHEQUE_IN_HAND"
        else:
            reconciled_status = "OPEN_UNPAID"

        ar_rows.append({
            "ar_line_id": len(ar_rows) + 1,
            "source_excel_row": r,
            "customer_party_id": pid,
            "sales_inv_no": inv_no,
            "inv_date": inv_date.isoformat(),
            "payment_terms_days": terms,
            "due_date": due_dt.isoformat(),
            "billed_gross_tranche_aed": inv_amt,
            "received_posted_aed": rec_amt,
            "receipt_date": rec_date.isoformat() if rec_date else None,
            "cheque_token": cheque_token,
            "raw_status_flag": raw_status,
            "reconciled_collection_status": reconciled_status,
            "source_stock_tag": anon.mask_deal_tag(ws_v[f"L{r}"].value),
            "cleaning_note": note,
        })

    df_ar = pd.DataFrame(ar_rows)
    # Compute true invoice-level balance across instalments (fixing H18's +91,917.79 double-count!)
    inv_totals = df_ar.groupby("sales_inv_no")[["billed_gross_tranche_aed", "received_posted_aed"]].transform("sum")
    is_first_line = ~df_ar["sales_inv_no"].duplicated(keep="first")
    df_ar["invoice_outstanding_posted_aed"] = (
        (inv_totals["billed_gross_tranche_aed"] - inv_totals["received_posted_aed"]).round(2).where(is_first_line, 0.0)
    )
    log_action("PAYMENT RECEIVABLE", "AR-01", "Excluded accidental copy-paste block below Table1 (rows 58-120) & fixed H18 instalment balance bug", 63, "Eliminated duplicate INV/001 and AED 183,835.58 receivable overstatement on INV/013")
    log_action("PAYMENT RECEIVABLE", "AR-02", "Corrected 4 New-Year date typos (2025-01-15 -> 2026-01-15) and rescued 3 dates from CHEQ NO/TT column", 7, "Receipt dates cannot precede Nov/Dec 2025 invoice dates; rows 21-23 had Jan-2026 dates in Col J")

    # ==================================================================
    # SHEET 10: PAYMENT PAYBLE (`clean_payables_2025.csv`)
    # ==================================================================
    ws_v = wb_v["PAYMENT PAYBLE"]
    ap_rows = []
    last_pdc, last_due = 0, None
    for r in range(2, 98):
        sup_raw = ws_v[f"B{r}"].value
        if not sup_raw:
            continue
        ledger_mode = clean_text(ws_v[f"A{r}"].value).upper()
        role = "DOMESTIC_SUPPLIER" if ledger_mode == "PURCHASE" else "SERVICE_VENDOR"
        pid = anon.register_party(sup_raw, role, "UAE", None)
        raw_inv = clean_doc_id(ws_v[f"C{r}"].value) or f"UNNUMBERED_AP_ROW_{r}"
        inv_date = parse_excel_date(ws_v[f"D{r}"].value)
        note = None

        # Fix Row 66 mistyped service invoice number (reconciled by date 2025-10-31 & amount AED 7,945.00 to Services Row 40)
        if r == 66 and raw_inv == "40082" and inv_date == datetime.date(2025, 10, 31):
            raw_inv_fixed = "40046"
            note = "Corrected mistyped service bill number on Row 66 (reconciled by date 2025-10-31 & AED 7,945.00 to Services Row 40)"
        else:
            raw_inv_fixed = raw_inv

        if raw_inv_fixed.startswith("UNNUMBERED_"):
            inv_no = "UNNUMBERED_AP_BILL_01"
        elif ledger_mode == "PURCHASE":
            inv_no = anon.mask_doc("PUR_BILL", f"{pid}|{raw_inv_fixed}", "PUR_BILL", 3)
        else:
            inv_no = anon.mask_doc("SRV_BILL", f"{pid}|{raw_inv_fixed}", "SRV_BILL", 3)

        pdc_cell = ws_v[f"E{r}"].value
        pdc_days = int(pdc_cell) if pdc_cell is not None else last_pdc
        due_dt = parse_excel_date(ws_v[f"F{r}"].value) or (inv_date + datetime.timedelta(days=pdc_days))
        last_pdc, last_due = pdc_days, due_dt

        # Merged sub-rows (12-13, 59-62, 82) have None in Col G; keep 0.0 on sub-rows so sum(inv_amt_tranche) never double-counts!
        inv_amt = round(float(ws_v[f"G{r}"].value or 0.0), 2)
        paid_posted = round(float(ws_v[f"H{r}"].value or 0.0), 2)
        raw_cheq = clean_text(ws_v[f"J{r}"].value)
        raw_chq_dt = ws_v[f"K{r}"].value
        raw_status = int(ws_v[f"L{r}"].value or 0)

        # Rescue AED cheque amounts typed inside CHEQUE NO text on rows 61 & 62: ',000048 (AED-100000 )' & ',000049 (AED-69724)'
        m_emb = re.search(r"AED-\s*([\d,]+(?:\.\d+)?)", raw_cheq.upper())
        embedded_aed = float(m_emb.group(1).replace(",", "")) if (m_emb and paid_posted == 0.0) else 0.0
        paid_reconciled = round(paid_posted + embedded_aed, 2)
        if embedded_aed > 0:
            note = f"Extracted AED {embedded_aed:,.2f} cheque instalment embedded inside CHEQUE NO text"

        if isinstance(raw_chq_dt, str) and raw_chq_dt.strip().upper() == "12-DEP-25":
            chq_date = datetime.date(2025, 9, 12)
            pay_method = "Cheque"
            note = "Parsed typo '12-DEP-25' as 2025-09-12"
        elif isinstance(raw_chq_dt, str) and raw_chq_dt.strip().lower() == "cash":
            chq_date = None
            pay_method = "Cash (Pending)"
        else:
            chq_date = parse_excel_date(raw_chq_dt)
            pay_method = "Cheque" if raw_cheq else ("Settled/Offset" if paid_reconciled > 0 else "Unpaid")

        ap_rows.append({
            "ap_line_id": len(ap_rows) + 1,
            "source_excel_row": r,
            "source_ledger": ledger_mode,
            "supplier_party_id": pid,
            "supplier_inv_no": inv_no,
            "inv_date": inv_date.isoformat(),
            "pdc_credit_days": pdc_days,
            "due_date": due_dt.isoformat(),
            "billed_net_of_cn_aed": inv_amt,
            "paid_posted_aed": paid_posted,
            "paid_reconciled_aed": paid_reconciled,
            "payment_method": pay_method,
            "cheque_token": anon.mask_cheque(raw_cheq),
            "cheque_date": chq_date.isoformat() if chq_date else None,
            "raw_status_flag": raw_status,
            "deal_allocation_tag": anon.mask_deal_tag(ws_v[f"M{r}"].value),
            "cleaning_note": note,
        })

    df_ap = pd.DataFrame(ap_rows)
    ap_key = ["source_ledger", "supplier_party_id", "supplier_inv_no"]
    ap_grp = df_ap.groupby(ap_key)[["billed_net_of_cn_aed", "paid_reconciled_aed"]].transform("sum")
    is_ap_first = ~df_ap.duplicated(subset=ap_key, keep="first")
    df_ap["invoice_balance_reconciled_aed"] = (
        (ap_grp["billed_net_of_cn_aed"] - ap_grp["paid_reconciled_aed"]).round(2).where(is_ap_first, 0.0)
    )
    df_ap["reconciled_payment_status"] = df_ap.apply(
        lambda x: "PAID_RECONCILED" if x["paid_reconciled_aed"] > 0 and x["raw_status_flag"] == 1
        else ("CHEQUE_ISSUED_UNPOSTED_AMT" if x["raw_status_flag"] == 1 and x["cheque_token"]
              else ("SETTLED_MULTI_CHEQUE_SUBROW" if x["raw_status_flag"] == 1 else "OPEN_UNPAID")),
        axis=1,
    )
    log_action("PAYMENT PAYBLE", "AP-01", "Unmerged 8 multi-cheque blocks, rescued AED 169,724 from CHEQUE NO text & computed missing Dec-2025 balances", 15, "Rows 61-62 embedded cheque amounts in Col J; rows 90-97 (AED 1,069,437.45 unpaid) had blank BALANCE cells")
    log_action("PAYMENT PAYBLE", "AP-02", "Corrected Row 66 mistyped invoice 40082 -> 40046 and '12-DEP-25' date typo", 2, "Restored 100% foreign-key match across all 47 numbered service payable rows")

    # ==================================================================
    # 5. Build Master Counterparty Dimension, Audit Log & Verify Cross-Sheet FKs
    # ==================================================================
    df_dim_parties, df_pii_map = anon.build_dimension_and_private_map()
    log_action("ALL SHEETS", "ENT-01", f"Canonicalized 18 multi-spelling alias rules into {len(df_dim_parties)} unique anonymized counterparties", 680, "Stripped tabs/newlines/quotes, unified legal suffixes & typos, and mapped all PII to deterministic tokens")
    log_action("ALL SHEETS", "DOC-01", "Deterministically anonymized all invoice, bill, contract, PO, credit note, and voucher IDs (Option A)", 650, "Removed raw company prefix and external vendor/mill contract codes while preserving 100% cross-sheet FK integrity")
    df_audit = pd.DataFrame(AUDIT_LOG)

    # --- Referential Integrity Verification ---
    assert set(df_sales_cns["linked_sales_inv_no"]).issubset(set(df_sales["document_no"])), "CN PRIME FK broken!"
    assert set(df_ar["sales_inv_no"]).issubset(set(df_sales["document_no"])), "AR -> SALSE FK broken!"
    pur_keys = set(zip(df_purchases["supplier_party_id"], df_purchases["supplier_inv_no"]))
    cnp_keys = set(zip(df_pur_cns["supplier_party_id"], df_pur_cns["linked_supplier_inv_no"]))
    assert cnp_keys.issubset(pur_keys), f"CN PARTY FK broken: {cnp_keys - pur_keys}"
    ap_pur_keys = set(zip(df_ap[df_ap.source_ledger == "PURCHASE"]["supplier_party_id"], df_ap[df_ap.source_ledger == "PURCHASE"]["supplier_inv_no"]))
    assert ap_pur_keys.issubset(pur_keys), f"AP PURCHASE FK broken: {ap_pur_keys - pur_keys}"
    srv_keys = set(zip(df_services["vendor_party_id"], df_services["service_inv_no"]))
    ap_srv_numbered = df_ap[(df_ap.source_ledger == "SERVICES") & (~df_ap.supplier_inv_no.str.startswith("UNNUMBERED_"))]
    ap_srv_keys = set(zip(ap_srv_numbered["supplier_party_id"], ap_srv_numbered["supplier_inv_no"]))
    assert ap_srv_keys.issubset(srv_keys), f"AP SERVICES FK broken: {ap_srv_keys - srv_keys}"
    print("[OK] 100% of verified cross-sheet foreign keys reconcile cleanly!")

    # ==================================================================
    # 6. Write CSVs, Private PII Map, and Multi-Sheet Cleaned Excel Workbook
    # ==================================================================
    tables = {
        "dim_counterparties": df_dim_parties,
        "clean_purchases": df_purchases,
        "clean_purchase_credit_notes": df_pur_cns,
        "clean_domestic_sales": df_sales,
        "clean_voided_sales_invoices": df_voided,
        "clean_sales_credit_notes": df_sales_cns,
        "clean_exports": df_exports,
        "clean_import_shipments": df_imp_shipments,
        "clean_import_payments": df_imp_payments,
        "clean_services": df_services,
        "clean_expenses": df_expenses,
        "clean_receivables_2025": df_ar,
        "clean_payables_2025": df_ap,
        "cleaning_audit_log": df_audit,
    }

    for name, df in tables.items():
        df.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)

    df_pii_map.to_csv(INTERNAL_DIR / "pii_anonymization_map.csv", index=False)

    # Write formatted multi-sheet Excel workbook (`cleaned_steel_analytics.xlsx`)
    xlsx_path = PROCESSED_DIR / "cleaned_steel_analytics.xlsx"
    index_rows = [{"table_name": k, "clean_rows": len(v), "columns": len(v.columns)} for k, v in tables.items()]
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        pd.DataFrame(index_rows).to_excel(writer, sheet_name="README_Index", index=False)
        for name, df in tables.items():
            sheet_title = name[:31]  # Excel 31-char sheet title limit
            df.to_excel(writer, sheet_name=sheet_title, index=False)
            ws_out = writer.sheets[sheet_title]
            ws_out.freeze_panes = "A2"

    # Re-verify raw workbook SHA-256 at the end of execution
    assert hashlib.sha256(RAW_FILE.read_bytes()).hexdigest() == EXPECTED_RAW_SHA256
    print("\nCLEANED DATASET SUMMARY")
    print(pd.DataFrame(index_rows).to_string(index=False))
    print(f"\n[OK] Wrote {len(tables)} CSV tables + {xlsx_path}")


if __name__ == "__main__":
    main()
