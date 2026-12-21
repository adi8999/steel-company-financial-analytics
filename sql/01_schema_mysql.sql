-- ============================================================================
-- Deliverable 5: MySQL 8.0+ Relational Database Schema
-- Project: End-to-End Steel Company Business & Financial Performance Analytics
-- ============================================================================
-- Design Principles:
--   1. Third Normal Form (3NF) Header-Line separation prevents M-to-N fan-out
--      when joining multi-line invoices to Credit Notes, AR, AP, or Payments.
--   2. Exact fixed-point arithmetic (`DECIMAL(14,2)` for money, `DECIMAL(12,3)`
--      for steel metric tonnage) prevents floating-point rounding drift.
--   3. Foreign Keys are defined ONLY where key uniqueness and 100% referential
--      evidence were verified in Phases 1-3 (zero invented relationships).
--   4. All confidential identifiers are anonymized (`PARTY_xxx`, `CHQ_xxx`, etc.).
-- ============================================================================

CREATE DATABASE IF NOT EXISTS steel_company_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE steel_company_analytics;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS payables_2025;
DROP TABLE IF EXISTS receivables_2025;
DROP TABLE IF EXISTS operating_expenses;
DROP TABLE IF EXISTS service_lines;
DROP TABLE IF EXISTS service_invoices;
DROP TABLE IF EXISTS import_payments;
DROP TABLE IF EXISTS import_shipments;
DROP TABLE IF EXISTS import_contracts;
DROP TABLE IF EXISTS export_lines;
DROP TABLE IF EXISTS export_invoices;
DROP TABLE IF EXISTS sales_credit_notes;
DROP TABLE IF EXISTS voided_sales_invoices;
DROP TABLE IF EXISTS domestic_sales_lines;
DROP TABLE IF EXISTS domestic_sales_documents;
DROP TABLE IF EXISTS purchase_credit_notes;
DROP TABLE IF EXISTS purchase_lines;
DROP TABLE IF EXISTS purchase_invoices;
DROP TABLE IF EXISTS dim_counterparties;

SET FOREIGN_KEY_CHECKS = 1;

-- ----------------------------------------------------------------------------
-- 1. Master Counterparty Dimension (97 canonical corporate entities)
-- ----------------------------------------------------------------------------
CREATE TABLE dim_counterparties (
    party_id                      VARCHAR(15)  NOT NULL,
    party_display_name            VARCHAR(100) NOT NULL,
    primary_role                  VARCHAR(60)  NOT NULL,
    is_customer                   TINYINT(1)   NOT NULL DEFAULT 0,
    is_domestic_supplier          TINYINT(1)   NOT NULL DEFAULT 0,
    is_overseas_supplier          TINYINT(1)   NOT NULL DEFAULT 0,
    is_service_vendor             TINYINT(1)   NOT NULL DEFAULT 0,
    is_expense_payee              TINYINT(1)   NOT NULL DEFAULT 0,
    is_dual_role_trader           TINYINT(1)   NOT NULL DEFAULT 0,
    country                       VARCHAR(50)  NOT NULL,
    uae_emirate                   VARCHAR(40)  NULL,
    raw_spelling_variants_merged  INT          NOT NULL DEFAULT 1,
    PRIMARY KEY (party_id),
    INDEX idx_party_role (primary_role),
    INDEX idx_party_country_emirate (country, uae_emirate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 2. Domestic Steel Purchase Invoices - Header (102 unique supplier bills)
--    Composite natural key: (supplier_party_id, supplier_inv_no)
-- ----------------------------------------------------------------------------
CREATE TABLE purchase_invoices (
    purchase_invoice_id  INT           NOT NULL,
    supplier_party_id    VARCHAR(15)   NOT NULL,
    supplier_inv_no      VARCHAR(50)   NOT NULL,
    supplier_emirate     VARCHAR(40)   NOT NULL,
    po_ref_no            VARCHAR(40)   NULL,
    inv_date             DATE          NOT NULL,
    reporting_month      DATE          NOT NULL,
    line_count           INT           NOT NULL,
    total_qty_mt         DECIMAL(12,3) NULL,
    invoice_net_aed      DECIMAL(14,2) NOT NULL,
    invoice_vat_aed      DECIMAL(14,2) NOT NULL,
    invoice_gross_aed    DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (purchase_invoice_id),
    UNIQUE KEY uq_purchase_supplier_inv (supplier_party_id, supplier_inv_no),
    INDEX idx_pur_inv_date (inv_date),
    INDEX idx_pur_month (reporting_month),
    CONSTRAINT fk_pur_inv_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 3. Domestic Steel Purchase Line Items (138 rows from `PURCHASE`)
-- ----------------------------------------------------------------------------
CREATE TABLE purchase_lines (
    purchase_line_id            INT           NOT NULL,
    purchase_invoice_id         INT           NOT NULL,
    source_excel_row            INT           NOT NULL,
    supplier_party_id           VARCHAR(15)   NOT NULL,
    supplier_emirate            VARCHAR(40)   NOT NULL,
    po_ref_no                   VARCHAR(40)   NULL,
    supplier_inv_no             VARCHAR(50)   NOT NULL,
    inv_date                    DATE          NOT NULL,
    reporting_month             DATE          NOT NULL,
    item_description            VARCHAR(160)  NULL,
    product_category            VARCHAR(60)   NOT NULL,
    steel_grade                 VARCHAR(30)   NULL,
    qty_pcs                     INT           NULL,
    qty_mt                      DECIMAL(12,3) NULL,
    unit_price_raw_aed          DECIMAL(12,2) NULL,
    pricing_basis               VARCHAR(25)   NOT NULL,
    effective_price_per_mt_aed  DECIMAL(12,2) NULL,
    net_amount_aed              DECIMAL(14,2) NOT NULL,
    vat_amount_aed              DECIMAL(14,2) NOT NULL,
    gross_amount_aed            DECIMAL(14,2) NOT NULL,
    vat_rate_pct                DECIMAL(5,2)  NOT NULL,
    is_line_item_detail         TINYINT(1)    NOT NULL,
    cleaning_note               VARCHAR(255)  NULL,
    PRIMARY KEY (purchase_line_id),
    INDEX idx_pur_line_inv (purchase_invoice_id),
    INDEX idx_pur_line_cat (product_category),
    CONSTRAINT fk_pur_line_header
        FOREIGN KEY (purchase_invoice_id) REFERENCES purchase_invoices (purchase_invoice_id),
    CONSTRAINT fk_pur_line_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 4. Supplier Purchase Credit Notes (5 rows from `CN PARTY`)
-- ----------------------------------------------------------------------------
CREATE TABLE purchase_credit_notes (
    purchase_cn_line_id     INT           NOT NULL,
    purchase_invoice_id     INT           NOT NULL,
    source_excel_row        INT           NOT NULL,
    supplier_party_id       VARCHAR(15)   NOT NULL,
    supplier_emirate        VARCHAR(40)   NOT NULL,
    credit_note_no          VARCHAR(40)   NOT NULL,
    raw_inv_ref             VARCHAR(50)   NOT NULL,
    linked_supplier_inv_no  VARCHAR(50)   NOT NULL,
    cn_date                 DATE          NOT NULL,
    reporting_month         DATE          NOT NULL,
    item_description        VARCHAR(160)  NOT NULL,
    product_category        VARCHAR(60)   NOT NULL,
    steel_grade             VARCHAR(30)   NULL,
    qty_pcs                 INT           NULL,
    qty_mt                  DECIMAL(12,3) NOT NULL,
    unit_price_per_mt_aed   DECIMAL(12,2) NOT NULL,
    net_credit_aed          DECIMAL(14,2) NOT NULL,
    vat_credit_aed          DECIMAL(14,2) NOT NULL,
    gross_credit_aed        DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (purchase_cn_line_id),
    CONSTRAINT fk_pur_cn_invoice
        FOREIGN KEY (purchase_invoice_id) REFERENCES purchase_invoices (purchase_invoice_id),
    CONSTRAINT fk_pur_cn_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 5. Domestic Sales Documents - Header (143 unique Tax Invoices & Delivery Notes)
-- ----------------------------------------------------------------------------
CREATE TABLE domestic_sales_documents (
    document_no                  VARCHAR(40)   NOT NULL,
    document_type                VARCHAR(20)   NOT NULL,
    customer_party_id            VARCHAR(15)   NOT NULL,
    customer_emirate             VARCHAR(40)   NOT NULL,
    inv_date                     DATE          NOT NULL,
    reporting_month              DATE          NOT NULL,
    line_count                   INT           NOT NULL,
    total_qty_mt_clean           DECIMAL(12,3) NULL,
    doc_net_aed                  DECIMAL(14,2) NOT NULL,
    doc_vat_aed                  DECIMAL(14,2) NOT NULL,
    doc_gross_aed                DECIMAL(14,2) NOT NULL,
    has_suspected_duplicate_key  TINYINT(1)    NOT NULL DEFAULT 0,
    PRIMARY KEY (document_no),
    INDEX idx_dom_doc_date (inv_date),
    INDEX idx_dom_doc_month (reporting_month),
    INDEX idx_dom_doc_type (document_type),
    CONSTRAINT chk_dom_doc_type
        CHECK (document_type IN ('TAX_INVOICE', 'DELIVERY_NOTE')),
    CONSTRAINT fk_dom_doc_customer
        FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 6. Domestic Sales Line Items (174 active rows from `SALSE`)
-- ----------------------------------------------------------------------------
CREATE TABLE domestic_sales_lines (
    sales_line_id               INT           NOT NULL,
    source_excel_row            INT           NOT NULL,
    document_no                 VARCHAR(40)   NOT NULL,
    document_type               VARCHAR(20)   NOT NULL,
    customer_party_id           VARCHAR(15)   NOT NULL,
    customer_emirate            VARCHAR(40)   NOT NULL,
    inv_date                    DATE          NOT NULL,
    reporting_month             DATE          NOT NULL,
    item_description            VARCHAR(160)  NULL,
    product_category            VARCHAR(60)   NOT NULL,
    steel_grade                 VARCHAR(30)   NULL,
    qty_pcs                     INT           NULL,
    qty_mt_raw                  DECIMAL(12,3) NULL,
    qty_mt_clean                DECIMAL(12,3) NULL,
    unit_price_raw_aed          DECIMAL(12,2) NULL,
    pricing_basis               VARCHAR(25)   NOT NULL,
    effective_price_per_mt_aed  DECIMAL(12,2) NULL,
    net_amount_aed              DECIMAL(14,2) NOT NULL,
    vat_amount_aed              DECIMAL(14,2) NOT NULL,
    gross_amount_aed            DECIMAL(14,2) NOT NULL,
    deal_batch_tag              VARCHAR(30)   NULL,
    is_suspected_duplicate_key  TINYINT(1)    NOT NULL DEFAULT 0,
    anomaly_flag                VARCHAR(100)  NULL,
    PRIMARY KEY (sales_line_id),
    INDEX idx_sal_line_doc (document_no),
    INDEX idx_sal_line_cat (product_category),
    CONSTRAINT fk_sal_line_doc
        FOREIGN KEY (document_no) REFERENCES domestic_sales_documents (document_no),
    CONSTRAINT fk_sal_line_customer
        FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 7. Voided Domestic Sales Invoices (15 `INV-CANCELLED` sequence numbers)
-- ----------------------------------------------------------------------------
CREATE TABLE voided_sales_invoices (
    sales_inv_no      VARCHAR(40) NOT NULL,
    void_id           INT         NOT NULL,
    source_excel_row  INT         NOT NULL,
    recorded_month    DATE        NULL,
    status            VARCHAR(20) NOT NULL,
    PRIMARY KEY (sales_inv_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 8. Customer Tax Credit Notes (6 rows from `CN PRIME`)
-- ----------------------------------------------------------------------------
CREATE TABLE sales_credit_notes (
    sales_cn_line_id        INT           NOT NULL,
    source_excel_row        INT           NOT NULL,
    credit_note_no          VARCHAR(40)   NOT NULL,
    linked_sales_inv_no     VARCHAR(40)   NOT NULL,
    customer_party_id       VARCHAR(15)   NOT NULL,
    customer_emirate        VARCHAR(40)   NOT NULL,
    cn_date                 DATE          NOT NULL,
    reporting_month         DATE          NOT NULL,
    item_description        VARCHAR(160)  NOT NULL,
    product_category        VARCHAR(60)   NOT NULL,
    steel_grade             VARCHAR(30)   NULL,
    qty_pcs                 INT           NOT NULL,
    unit_price_per_pcs_aed  DECIMAL(12,2) NOT NULL,
    net_credit_aed          DECIMAL(14,2) NOT NULL,
    vat_credit_aed          DECIMAL(14,2) NOT NULL,
    gross_credit_aed        DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (sales_cn_line_id),
    INDEX idx_sal_cn_inv (linked_sales_inv_no),
    CONSTRAINT fk_sal_cn_doc
        FOREIGN KEY (linked_sales_inv_no) REFERENCES domestic_sales_documents (document_no),
    CONSTRAINT fk_sal_cn_customer
        FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 9. Export Commercial Invoices - Header (63 unique KSA invoices)
-- ----------------------------------------------------------------------------
CREATE TABLE export_invoices (
    export_inv_no        VARCHAR(40)   NOT NULL,
    customer_party_id    VARCHAR(15)   NOT NULL,
    destination_country  VARCHAR(40)   NOT NULL,
    destination_city     VARCHAR(40)   NOT NULL,
    customer_tax_token   VARCHAR(25)   NULL,
    inv_date             DATE          NOT NULL,
    reporting_month      DATE          NOT NULL,
    line_count           INT           NOT NULL,
    total_qty_pcs        INT           NOT NULL,
    total_qty_mt_clean   DECIMAL(12,3) NOT NULL,
    invoice_net_aed      DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (export_inv_no),
    INDEX idx_exp_inv_date (inv_date),
    INDEX idx_exp_month (reporting_month),
    CONSTRAINT fk_exp_inv_customer
        FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 10. Export Commercial Invoice Line Items (271 rows from `Export`)
-- ----------------------------------------------------------------------------
CREATE TABLE export_lines (
    export_line_id              INT           NOT NULL,
    source_excel_row            INT           NOT NULL,
    export_inv_no               VARCHAR(40)   NOT NULL,
    customer_party_id           VARCHAR(15)   NOT NULL,
    destination_country         VARCHAR(40)   NOT NULL,
    destination_city            VARCHAR(40)   NOT NULL,
    customer_tax_token          VARCHAR(25)   NULL,
    inv_date                    DATE          NOT NULL,
    reporting_month             DATE          NOT NULL,
    item_description            VARCHAR(160)  NOT NULL,
    product_category            VARCHAR(60)   NOT NULL,
    steel_grade                 VARCHAR(30)   NULL,
    qty_pcs                     INT           NOT NULL,
    qty_mt_raw                  DECIMAL(12,3) NOT NULL,
    qty_mt_clean                DECIMAL(12,3) NOT NULL,
    effective_price_per_mt_aed  DECIMAL(12,2) NOT NULL,
    net_amount_aed              DECIMAL(14,2) NOT NULL,
    vat_amount_aed              DECIMAL(14,2) NOT NULL DEFAULT 0.00,
    gross_amount_aed            DECIMAL(14,2) NOT NULL,
    anomaly_flag                VARCHAR(100)  NULL,
    PRIMARY KEY (export_line_id),
    INDEX idx_exp_line_inv (export_inv_no),
    INDEX idx_exp_line_cat (product_category),
    CONSTRAINT fk_exp_line_header
        FOREIGN KEY (export_inv_no) REFERENCES export_invoices (export_inv_no),
    CONSTRAINT fk_exp_line_customer
        FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 11. Overseas Import Mill Contracts - Header (12 contracts from `Import`)
--     Prevents M-to-N fan-out between multi-shipment contracts & wire payments!
-- ----------------------------------------------------------------------------
CREATE TABLE import_contracts (
    contract_key            VARCHAR(50)   NOT NULL,
    supplier_party_id       VARCHAR(15)   NOT NULL,
    origin_country          VARCHAR(40)   NOT NULL,
    contract_date           DATE          NULL,
    primary_item_family     VARCHAR(100)  NOT NULL,
    shipment_count          INT           NOT NULL,
    total_qty_mt            DECIMAL(12,3) NULL,
    contract_value_usd      DECIMAL(14,2) NOT NULL,
    contract_value_aed_peg  DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (contract_key),
    CONSTRAINT fk_imp_cnt_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 12. Overseas Import Shipments / Commercial Invoices (17 rows from `Import`)
-- ----------------------------------------------------------------------------
CREATE TABLE import_shipments (
    import_shipment_id      INT           NOT NULL,
    source_excel_row        INT           NOT NULL,
    contract_key            VARCHAR(50)   NOT NULL,
    contract_date           DATE          NULL,
    supplier_party_id       VARCHAR(15)   NOT NULL,
    origin_country          VARCHAR(40)   NOT NULL,
    mill_inv_no             VARCHAR(50)   NOT NULL,
    inv_date                DATE          NOT NULL,
    reporting_month         DATE          NOT NULL,
    item_description        VARCHAR(100)  NOT NULL,
    product_category        VARCHAR(60)   NOT NULL,
    qty_mt                  DECIMAL(12,3) NULL,
    unit_price_per_mt_usd   DECIMAL(12,2) NULL,
    inv_value_usd           DECIMAL(14,2) NOT NULL,
    inv_value_aed_peg       DECIMAL(14,2) NOT NULL,
    cargo_status            VARCHAR(30)   NOT NULL,
    received_date           DATE          NULL,
    stock_disposition_tag   VARCHAR(40)   NOT NULL,
    cleaning_note           VARCHAR(255)  NULL,
    PRIMARY KEY (import_shipment_id),
    UNIQUE KEY uq_import_mill_inv (mill_inv_no),
    INDEX idx_imp_ship_date (inv_date),
    CONSTRAINT fk_imp_ship_contract
        FOREIGN KEY (contract_key) REFERENCES import_contracts (contract_key),
    CONSTRAINT fk_imp_ship_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 13. Overseas Import USD Wire Payment Instalments (36 rows from `Import`)
-- ----------------------------------------------------------------------------
CREATE TABLE import_payments (
    import_payment_id  INT           NOT NULL,
    source_excel_row   INT           NOT NULL,
    contract_key       VARCHAR(50)   NOT NULL,
    supplier_party_id  VARCHAR(15)   NOT NULL,
    payment_date       DATE          NOT NULL,
    reporting_month    DATE          NOT NULL,
    payment_type       VARCHAR(30)   NOT NULL,
    payment_usd        DECIMAL(14,2) NOT NULL,
    payment_aed_peg    DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (import_payment_id),
    INDEX idx_imp_pay_date (payment_date),
    CONSTRAINT fk_imp_pay_contract
        FOREIGN KEY (contract_key) REFERENCES import_contracts (contract_key),
    CONSTRAINT fk_imp_pay_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 14. Logistics, Slitting & Clearing Bills - Header (145 unique vendor bills)
-- ----------------------------------------------------------------------------
CREATE TABLE service_invoices (
    service_invoice_id            INT           NOT NULL,
    vendor_party_id               VARCHAR(15)   NOT NULL,
    service_inv_no                VARCHAR(50)   NOT NULL,
    vendor_emirate                VARCHAR(40)   NULL,
    inv_date                      DATE          NOT NULL,
    reporting_month               DATE          NOT NULL,
    line_count                    INT           NOT NULL,
    invoice_raw_net_aed           DECIMAL(14,2) NOT NULL,
    invoice_opex_net_aed          DECIMAL(14,2) NOT NULL,
    invoice_passthrough_base_aed  DECIMAL(14,2) NOT NULL,
    invoice_capex_net_aed         DECIMAL(14,2) NOT NULL,
    invoice_vat_aed               DECIMAL(14,2) NOT NULL,
    invoice_raw_gross_aed         DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (service_invoice_id),
    UNIQUE KEY uq_service_vendor_inv (vendor_party_id, service_inv_no),
    INDEX idx_srv_inv_date (inv_date),
    CONSTRAINT fk_srv_inv_vendor
        FOREIGN KEY (vendor_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 15. Logistics, Slitting & Clearing Bill Lines (171 rows from `Services`)
--     Note: `linked_doc_ref` is kept as an indexed attribute (NOT a hard FK)
--     because raw entries concatenate multiple POs/Invoices/DNs in one string.
-- ----------------------------------------------------------------------------
CREATE TABLE service_lines (
    service_line_id             INT           NOT NULL,
    service_invoice_id          INT           NOT NULL,
    source_excel_row            INT           NOT NULL,
    vendor_party_id             VARCHAR(15)   NOT NULL,
    vendor_emirate              VARCHAR(40)   NULL,
    service_inv_no              VARCHAR(50)   NOT NULL,
    inv_date                    DATE          NOT NULL,
    reporting_month             DATE          NOT NULL,
    linked_doc_ref              VARCHAR(100)  NULL,
    service_category            VARCHAR(60)   NOT NULL,
    accounting_treatment        VARCHAR(40)   NOT NULL,
    raw_net_amount_aed          DECIMAL(14,2) NOT NULL,
    opex_net_aed                DECIMAL(14,2) NOT NULL,
    passthrough_cargo_base_aed  DECIMAL(14,2) NOT NULL,
    capex_net_aed               DECIMAL(14,2) NOT NULL,
    vat_amount_aed              DECIMAL(14,2) NOT NULL,
    raw_gross_amount_aed        DECIMAL(14,2) NOT NULL,
    cleaning_note               VARCHAR(255)  NULL,
    PRIMARY KEY (service_line_id),
    INDEX idx_srv_line_cat (service_category),
    INDEX idx_srv_line_ref (linked_doc_ref),
    CONSTRAINT fk_srv_line_header
        FOREIGN KEY (service_invoice_id) REFERENCES service_invoices (service_invoice_id),
    CONSTRAINT fk_srv_line_vendor
        FOREIGN KEY (vendor_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 16. General, Administrative & Payroll Expenses (63 rows from `Expenses`)
--     `vendor_party_id` is populated when payee is a corporate counterparty and
--     NULL for internal `PAYROLL_POOL`, `GOVT_*`, or individual agents.
-- ----------------------------------------------------------------------------
CREATE TABLE operating_expenses (
    expense_id                  INT           NOT NULL,
    source_sr_no                INT           NOT NULL,
    source_excel_row            INT           NOT NULL,
    expense_category            VARCHAR(50)   NOT NULL,
    payee_anonymized_id         VARCHAR(40)   NOT NULL,
    vendor_party_id             VARCHAR(15)   NULL,
    voucher_no                  VARCHAR(50)   NULL,
    expense_date                DATE          NOT NULL,
    reporting_month             DATE          NOT NULL,
    payment_date                DATE          NULL,
    payment_method              VARCHAR(30)   NOT NULL,
    payment_status              VARCHAR(20)   NOT NULL,
    amount_aed                  DECIMAL(14,2) NOT NULL,
    is_suspected_duplicate_key  TINYINT(1)    NOT NULL DEFAULT 0,
    cleaning_note               VARCHAR(255)  NULL,
    PRIMARY KEY (expense_id),
    INDEX idx_expn_month (reporting_month),
    INDEX idx_expn_cat (expense_category),
    CONSTRAINT fk_expn_vendor
        FOREIGN KEY (vendor_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 17. Accounts Receivable Sub-Ledger - 2025 Domestic Sales (41 rows)
-- ----------------------------------------------------------------------------
CREATE TABLE receivables_2025 (
    ar_line_id                      INT           NOT NULL,
    source_excel_row                INT           NOT NULL,
    customer_party_id               VARCHAR(15)   NOT NULL,
    sales_inv_no                    VARCHAR(40)   NOT NULL,
    inv_date                        DATE          NOT NULL,
    payment_terms_days              INT           NOT NULL,
    due_date                        DATE          NOT NULL,
    billed_gross_tranche_aed        DECIMAL(14,2) NOT NULL,
    received_posted_aed             DECIMAL(14,2) NOT NULL,
    receipt_date                    DATE          NULL,
    cheque_token                    VARCHAR(20)   NULL,
    raw_status_flag                 TINYINT(1)    NOT NULL,
    reconciled_collection_status    VARCHAR(40)   NOT NULL,
    source_stock_tag                VARCHAR(30)   NULL,
    invoice_outstanding_posted_aed  DECIMAL(14,2) NOT NULL,
    cleaning_note                   VARCHAR(255)  NULL,
    PRIMARY KEY (ar_line_id),
    INDEX idx_ar_inv (sales_inv_no),
    INDEX idx_ar_status (reconciled_collection_status),
    CONSTRAINT fk_ar_sales_doc
        FOREIGN KEY (sales_inv_no) REFERENCES domestic_sales_documents (document_no),
    CONSTRAINT fk_ar_customer
        FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties (party_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- 18. Accounts Payable & PDC Register - 2025 Purchases & Services (96 rows)
--     Uses typed nullable FKs (`linked_purchase_invoice_id` vs
--     `linked_service_invoice_id`) so 100% of numbered PURCHASE (48/48) and
--     SERVICES (47/47) payable rows enforce hard InnoDB Foreign Keys!
-- ----------------------------------------------------------------------------
CREATE TABLE payables_2025 (
    ap_line_id                      INT           NOT NULL,
    source_excel_row                INT           NOT NULL,
    source_ledger                   VARCHAR(20)   NOT NULL,
    supplier_party_id               VARCHAR(15)   NOT NULL,
    supplier_inv_no                 VARCHAR(50)   NOT NULL,
    linked_purchase_invoice_id      INT           NULL,
    linked_service_invoice_id       INT           NULL,
    inv_date                        DATE          NOT NULL,
    pdc_credit_days                 INT           NOT NULL,
    due_date                        DATE          NOT NULL,
    billed_net_of_cn_aed            DECIMAL(14,2) NOT NULL,
    paid_posted_aed                 DECIMAL(14,2) NOT NULL,
    paid_reconciled_aed             DECIMAL(14,2) NOT NULL,
    payment_method                  VARCHAR(30)   NOT NULL,
    cheque_token                    VARCHAR(20)   NULL,
    cheque_date                     DATE          NULL,
    raw_status_flag                 TINYINT(1)    NOT NULL,
    deal_allocation_tag             VARCHAR(30)   NULL,
    invoice_balance_reconciled_aed  DECIMAL(14,2) NOT NULL,
    reconciled_payment_status       VARCHAR(40)   NOT NULL,
    cleaning_note                   VARCHAR(255)  NULL,
    PRIMARY KEY (ap_line_id),
    INDEX idx_ap_due_date (due_date),
    INDEX idx_ap_status (reconciled_payment_status),
    CONSTRAINT chk_ap_ledger
        CHECK (source_ledger IN ('PURCHASE', 'SERVICES')),
    CONSTRAINT chk_ap_exclusive_fk
        CHECK (NOT (linked_purchase_invoice_id IS NOT NULL AND linked_service_invoice_id IS NOT NULL)),
    CONSTRAINT fk_ap_supplier
        FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties (party_id),
    CONSTRAINT fk_ap_purchase_inv
        FOREIGN KEY (linked_purchase_invoice_id) REFERENCES purchase_invoices (purchase_invoice_id),
    CONSTRAINT fk_ap_service_inv
        FOREIGN KEY (linked_service_invoice_id) REFERENCES service_invoices (service_invoice_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
