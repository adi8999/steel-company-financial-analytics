-- =============================================================================
-- Steel Company Business & Financial Analytics (UAE)
-- Layer 1: Raw Mirror Staging Tables (`steel_stg`)
-- =============================================================================
-- Mirrors all 10 confirmed worksheets of `data/raw/2-ALL REPORT.xlsx`.
-- Every source cell is stored verbatim as TEXT so zero numeric truncation,
-- Excel date bugs, or tab-polluted strings are lost prior to quarantine.
-- Composite PK `(source_sha256, _source_row_num)` guarantees idempotent loads.
-- =============================================================================

USE steel_stg;

-- 1. Sheet: PURCHASE (178 x 17)
CREATE TABLE IF NOT EXISTS stg_purchase (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_months        TEXT NULL, raw_mode TEXT NULL, raw_supplier_name TEXT NULL, raw_state TEXT NULL,
    raw_po_ref_no     TEXT NULL, raw_inv_no TEXT NULL, raw_inv_date TEXT NULL, raw_item_name TEXT NULL,
    raw_grade         TEXT NULL, raw_qty_pcs TEXT NULL, raw_qty_mt TEXT NULL, raw_price TEXT NULL,
    raw_net_amount    TEXT NULL, raw_vat_5pct TEXT NULL, raw_total_amount TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_pur_batch (_batch_id)
) ENGINE=InnoDB;

-- 2. Sheet: CN PRIME (42 x 16) — Sales Credit Notes
CREATE TABLE IF NOT EXISTS stg_cn_prime (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_months        TEXT NULL, raw_mode TEXT NULL, raw_buyers_name TEXT NULL, raw_state TEXT NULL,
    raw_inv_ref       TEXT NULL, raw_tax_cn_no TEXT NULL, raw_inv_date TEXT NULL, raw_item_name TEXT NULL,
    raw_grade         TEXT NULL, raw_qty_pcs TEXT NULL, raw_qty_mt TEXT NULL, raw_price TEXT NULL,
    raw_net_amount    TEXT NULL, raw_vat_5pct TEXT NULL, raw_total_amount TEXT NULL, raw_remarks TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_cnp_batch (_batch_id)
) ENGINE=InnoDB;

-- 3. Sheet: SALSE (212 x 15) — Domestic Sales & Delivery Notes
CREATE TABLE IF NOT EXISTS stg_salse (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_months        TEXT NULL, raw_mode TEXT NULL, raw_customer_name TEXT NULL, raw_state TEXT NULL,
    raw_inv_no        TEXT NULL, raw_inv_date TEXT NULL, raw_item_name TEXT NULL, raw_qty_pcs TEXT NULL,
    raw_qty_mt        TEXT NULL, raw_price TEXT NULL, raw_net_amount TEXT NULL, raw_vat_5pct TEXT NULL,
    raw_total_amount  TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_sal_batch (_batch_id)
) ENGINE=InnoDB;

-- 4. Sheet: CN PARTY (42 x 16) — Purchase Credit Notes
CREATE TABLE IF NOT EXISTS stg_cn_party (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_months        TEXT NULL, raw_mode TEXT NULL, raw_supplier_name TEXT NULL, raw_state TEXT NULL,
    raw_inv_ref       TEXT NULL, raw_cn_no TEXT NULL, raw_inv_date TEXT NULL, raw_item_name TEXT NULL,
    raw_grade         TEXT NULL, raw_qty_pcs TEXT NULL, raw_qty_mt TEXT NULL, raw_price TEXT NULL,
    raw_net_amount    TEXT NULL, raw_vat_5pct TEXT NULL, raw_total_amount TEXT NULL, raw_remarks TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_cnpt_batch (_batch_id)
) ENGINE=InnoDB;

-- 5. Sheet: Services (240 x 14) — Clearing / Slitting / Logistics / CapEx
CREATE TABLE IF NOT EXISTS stg_services (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_months        TEXT NULL, raw_mode TEXT NULL, raw_supplier_name TEXT NULL, raw_state TEXT NULL,
    raw_inv_no        TEXT NULL, raw_inv_date TEXT NULL, raw_ref_no TEXT NULL, raw_weight_mt TEXT NULL,
    raw_net_amount    TEXT NULL, raw_vat_5pct TEXT NULL, raw_total_amount TEXT NULL,
    raw_remarks_1     TEXT NULL, raw_remarks_2 TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_srv_batch (_batch_id)
) ENGINE=InnoDB;

-- 6. Sheet: Expenses (79 x 8) — Operating Expenses
CREATE TABLE IF NOT EXISTS stg_expenses (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_sr_no         TEXT NULL, raw_paid_to TEXT NULL, raw_inv_no TEXT NULL, raw_inv_date TEXT NULL,
    raw_amount        TEXT NULL, raw_payment_date TEXT NULL, raw_remarks_1 TEXT NULL, raw_remarks_2 TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_exp_batch (_batch_id)
) ENGINE=InnoDB;

-- 7. Sheet: Export (346 x 12) — KSA Overland Exports (0% VAT)
CREATE TABLE IF NOT EXISTS stg_export (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_months        TEXT NULL, raw_mode TEXT NULL, raw_customer_name TEXT NULL, raw_address TEXT NULL,
    raw_trn           TEXT NULL, raw_inv_no TEXT NULL, raw_inv_date TEXT NULL, raw_item_name TEXT NULL,
    raw_qty_nos       TEXT NULL, raw_qty_mt TEXT NULL, raw_net_amount TEXT NULL, raw_remarks TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_xpt_batch (_batch_id)
) ENGINE=InnoDB;

-- 8. Sheet: Import (67 x 16) — Overseas Mill Imports (USD -> AED Peg)
CREATE TABLE IF NOT EXISTS stg_import (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_sr_no         TEXT NULL, raw_customer_name TEXT NULL, raw_address TEXT NULL, raw_item TEXT NULL,
    raw_contract_no   TEXT NULL, raw_contract_date TEXT NULL, raw_inv_no TEXT NULL, raw_inv_date TEXT NULL,
    raw_qty_mt        TEXT NULL, raw_inv_value_usd TEXT NULL, raw_payment_usd TEXT NULL, raw_payment_date TEXT NULL,
    raw_remarks_1     TEXT NULL, raw_cargo_status TEXT NULL, raw_received_date TEXT NULL, raw_remarks_2 TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_imp_batch (_batch_id)
) ENGINE=InnoDB;

-- 9. Sheet: PAYMENT RECEIVABLE (120 x 12) — 2025 Domestic AR
CREATE TABLE IF NOT EXISTS stg_payment_receivable (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_buyer_name    TEXT NULL, raw_sales_inv_no TEXT NULL, raw_inv_date TEXT NULL, raw_payment_terms TEXT NULL,
    raw_due_date      TEXT NULL, raw_inv_amount TEXT NULL, raw_receiving_amount TEXT NULL, raw_difference TEXT NULL,
    raw_receipt_date  TEXT NULL, raw_cheq_tt TEXT NULL, raw_status TEXT NULL, raw_col1 TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_ar_batch (_batch_id)
) ENGINE=InnoDB;

-- 10. Sheet: PAYMENT PAYBLE (106 x 13) — 2025 Domestic AP
CREATE TABLE IF NOT EXISTS stg_payment_payable (
    _source_sha256    CHAR(64)        NOT NULL,
    _source_row_num   INT             NOT NULL,
    _batch_id         VARCHAR(64)     NOT NULL,
    _source_file      VARCHAR(255)    NOT NULL,
    _loaded_at        DATETIME(3)     NOT NULL,
    _raw_payload_json JSON            NOT NULL,
    raw_mode          TEXT NULL, raw_supplier_name TEXT NULL, raw_inv_no TEXT NULL, raw_inv_date TEXT NULL,
    raw_pdc           TEXT NULL, raw_due_date TEXT NULL, raw_inv_amt TEXT NULL, raw_paid_amt TEXT NULL,
    raw_balance       TEXT NULL, raw_cheque_no TEXT NULL, raw_cheque_date TEXT NULL, raw_status TEXT NULL,
    PRIMARY KEY (_source_sha256, _source_row_num),
    KEY idx_stg_ap_batch (_batch_id)
) ENGINE=InnoDB;
