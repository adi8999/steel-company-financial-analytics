-- =============================================================================
-- Steel Company Business & Financial Analytics (UAE)
-- Layer 2: Normalized 18-Table 3NF Core Schema (`steel_core`)
-- =============================================================================
-- Precision invariants:
--   - All monetary amounts (AED / USD) : DECIMAL(18,4) — NEVER FLOAT/DOUBLE
--   - All weights / tonnage (MT)       : DECIMAL(18,3)
--   - All FX / VAT rates               : DECIMAL(10,6)
--   - Idempotent load keys             : Natural PKs + ON DUPLICATE KEY UPDATE
-- =============================================================================

USE steel_core;

-- 1. Counterparties Master
CREATE TABLE IF NOT EXISTS dim_counterparties (
    party_id                     VARCHAR(32)   NOT NULL,
    party_display_name           VARCHAR(180)  NOT NULL,
    primary_role                 VARCHAR(64)   NOT NULL,
    is_customer                  TINYINT(1)    NOT NULL DEFAULT 0,
    is_domestic_supplier         TINYINT(1)    NOT NULL DEFAULT 0,
    is_overseas_supplier         TINYINT(1)    NOT NULL DEFAULT 0,
    is_service_vendor            TINYINT(1)    NOT NULL DEFAULT 0,
    is_expense_payee             TINYINT(1)    NOT NULL DEFAULT 0,
    is_dual_role_trader          TINYINT(1)    NOT NULL DEFAULT 0,
    country                      VARCHAR(64)   NOT NULL DEFAULT 'UAE',
    uae_emirate                  VARCHAR(64)   NULL,
    raw_spelling_variants_merged INT           NOT NULL DEFAULT 1,
    _batch_id                    VARCHAR(64)   NOT NULL,
    _updated_at                  DATETIME(3)   NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (party_id),
    KEY idx_cp_role (primary_role),
    KEY idx_cp_country (country)
) ENGINE=InnoDB;

-- 2. Purchase Invoices (Header)
CREATE TABLE IF NOT EXISTS purchase_invoices (
    purchase_invoice_id   VARCHAR(64)    NOT NULL,
    supplier_party_id     VARCHAR(32)    NOT NULL,
    supplier_inv_no       VARCHAR(80)    NOT NULL,
    supplier_emirate      VARCHAR(64)    NULL,
    po_ref_no             VARCHAR(80)    NULL,
    inv_date              DATE           NOT NULL,
    reporting_month       DATE           NOT NULL,
    line_count            INT            NOT NULL,
    total_qty_mt          DECIMAL(18,3)  NULL,
    invoice_net_aed       DECIMAL(18,4)  NOT NULL,
    invoice_vat_aed       DECIMAL(18,4)  NOT NULL,
    invoice_gross_aed     DECIMAL(18,4)  NOT NULL,
    _batch_id             VARCHAR(64)    NOT NULL,
    PRIMARY KEY (purchase_invoice_id),
    UNIQUE KEY uq_pur_supp_inv (supplier_party_id, supplier_inv_no),
    KEY idx_pur_month (reporting_month),
    CONSTRAINT fk_pur_hdr_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 3. Purchase Lines (Detail)
CREATE TABLE IF NOT EXISTS purchase_lines (
    purchase_line_id          VARCHAR(64)    NOT NULL,
    purchase_invoice_id       VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    supplier_party_id         VARCHAR(32)    NOT NULL,
    supplier_emirate          VARCHAR(64)    NULL,
    po_ref_no                 VARCHAR(80)    NULL,
    supplier_inv_no           VARCHAR(80)    NOT NULL,
    inv_date                  DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    item_description          VARCHAR(255)   NULL,
    product_category          VARCHAR(100)   NULL,
    steel_grade               VARCHAR(80)    NULL,
    qty_pcs                   DECIMAL(18,2)  NULL,
    qty_mt                    DECIMAL(18,3)  NULL,
    unit_price_raw_aed        DECIMAL(18,4)  NULL,
    pricing_basis             VARCHAR(40)    NULL,
    effective_price_per_mt_aed DECIMAL(18,4) NULL,
    net_amount_aed            DECIMAL(18,4)  NOT NULL,
    vat_amount_aed            DECIMAL(18,4)  NOT NULL,
    gross_amount_aed          DECIMAL(18,4)  NOT NULL,
    vat_rate_pct              DECIMAL(10,6)  NOT NULL DEFAULT 5.000000,
    is_line_item_detail       TINYINT(1)     NOT NULL DEFAULT 1,
    cleaning_note             VARCHAR(255)   NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (purchase_line_id),
    KEY idx_purl_month (reporting_month),
    CONSTRAINT fk_purl_hdr FOREIGN KEY (purchase_invoice_id) REFERENCES purchase_invoices(purchase_invoice_id),
    CONSTRAINT fk_purl_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 4. Purchase Credit Notes
CREATE TABLE IF NOT EXISTS purchase_credit_notes (
    purchase_cn_line_id       VARCHAR(64)    NOT NULL,
    purchase_invoice_id       VARCHAR(64)    NULL,
    source_excel_row          INT            NOT NULL,
    supplier_party_id         VARCHAR(32)    NOT NULL,
    supplier_emirate          VARCHAR(64)    NULL,
    credit_note_no            VARCHAR(80)    NOT NULL,
    raw_inv_ref               VARCHAR(80)    NULL,
    linked_supplier_inv_no    VARCHAR(80)    NULL,
    cn_date                   DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    item_description          VARCHAR(255)   NULL,
    product_category          VARCHAR(100)   NULL,
    steel_grade               VARCHAR(80)    NULL,
    qty_pcs                   DECIMAL(18,2)  NULL,
    qty_mt                    DECIMAL(18,3)  NULL,
    unit_price_per_mt_aed     DECIMAL(18,4)  NULL,
    net_credit_aed            DECIMAL(18,4)  NOT NULL,
    vat_credit_aed            DECIMAL(18,4)  NOT NULL,
    gross_credit_aed          DECIMAL(18,4)  NOT NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (purchase_cn_line_id),
    CONSTRAINT fk_pcn_hdr FOREIGN KEY (purchase_invoice_id) REFERENCES purchase_invoices(purchase_invoice_id),
    CONSTRAINT fk_pcn_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 5. Domestic Sales Documents (Header)
CREATE TABLE IF NOT EXISTS domestic_sales_documents (
    document_no               VARCHAR(80)    NOT NULL,
    document_type             VARCHAR(32)    NOT NULL,
    customer_party_id         VARCHAR(32)    NOT NULL,
    customer_emirate          VARCHAR(64)    NULL,
    inv_date                  DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    line_count                INT            NOT NULL,
    total_qty_mt_clean        DECIMAL(18,3)  NULL,
    doc_net_aed               DECIMAL(18,4)  NOT NULL,
    doc_vat_aed               DECIMAL(18,4)  NOT NULL,
    doc_gross_aed             DECIMAL(18,4)  NOT NULL,
    has_suspected_duplicate_key TINYINT(1)   NOT NULL DEFAULT 0,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (document_no),
    KEY idx_dsd_month (reporting_month),
    CONSTRAINT fk_dsd_party FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 6. Domestic Sales Lines (Detail)
CREATE TABLE IF NOT EXISTS domestic_sales_lines (
    sales_line_id             VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    document_no               VARCHAR(80)    NOT NULL,
    document_type             VARCHAR(32)    NOT NULL,
    customer_party_id         VARCHAR(32)    NOT NULL,
    customer_emirate          VARCHAR(64)    NULL,
    inv_date                  DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    item_description          VARCHAR(255)   NULL,
    product_category          VARCHAR(100)   NULL,
    steel_grade               VARCHAR(80)    NULL,
    qty_pcs                   DECIMAL(18,2)  NULL,
    qty_mt_raw                DECIMAL(18,3)  NULL,
    qty_mt_clean              DECIMAL(18,3)  NULL,
    unit_price_raw_aed        DECIMAL(18,4)  NULL,
    pricing_basis             VARCHAR(40)    NULL,
    effective_price_per_mt_aed DECIMAL(18,4) NULL,
    net_amount_aed            DECIMAL(18,4)  NOT NULL,
    vat_amount_aed            DECIMAL(18,4)  NOT NULL,
    gross_amount_aed          DECIMAL(18,4)  NOT NULL,
    deal_batch_tag            VARCHAR(64)    NULL,
    is_suspected_duplicate_key TINYINT(1)    NOT NULL DEFAULT 0,
    anomaly_flag              VARCHAR(120)   NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (sales_line_id),
    KEY idx_dsl_month (reporting_month),
    CONSTRAINT fk_dsl_doc FOREIGN KEY (document_no) REFERENCES domestic_sales_documents(document_no),
    CONSTRAINT fk_dsl_party FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 7. Voided Sales Invoices
CREATE TABLE IF NOT EXISTS voided_sales_invoices (
    void_id                   VARCHAR(64)    NOT NULL,
    sales_inv_no              VARCHAR(80)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    recorded_month            DATE           NULL,
    status                    VARCHAR(40)    NOT NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (void_id)
) ENGINE=InnoDB;

-- 8. Sales Credit Notes
CREATE TABLE IF NOT EXISTS sales_credit_notes (
    sales_cn_line_id          VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    credit_note_no            VARCHAR(80)    NOT NULL,
    linked_sales_inv_no       VARCHAR(80)    NULL,
    customer_party_id         VARCHAR(32)    NOT NULL,
    customer_emirate          VARCHAR(64)    NULL,
    cn_date                   DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    item_description          VARCHAR(255)   NULL,
    product_category          VARCHAR(100)   NULL,
    steel_grade               VARCHAR(80)    NULL,
    qty_pcs                   DECIMAL(18,2)  NULL,
    unit_price_per_pcs_aed    DECIMAL(18,4)  NULL,
    net_credit_aed            DECIMAL(18,4)  NOT NULL,
    vat_credit_aed            DECIMAL(18,4)  NOT NULL,
    gross_credit_aed          DECIMAL(18,4)  NOT NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (sales_cn_line_id),
    CONSTRAINT fk_scn_doc FOREIGN KEY (linked_sales_inv_no) REFERENCES domestic_sales_documents(document_no),
    CONSTRAINT fk_scn_party FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 9. Export Invoices (Header)
CREATE TABLE IF NOT EXISTS export_invoices (
    export_inv_no             VARCHAR(80)    NOT NULL,
    customer_party_id         VARCHAR(32)    NOT NULL,
    destination_country       VARCHAR(64)    NOT NULL,
    destination_city          VARCHAR(80)    NULL,
    customer_tax_token        VARCHAR(64)    NULL,
    inv_date                  DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    line_count                INT            NOT NULL,
    total_qty_pcs             DECIMAL(18,2)  NULL,
    total_qty_mt_clean        DECIMAL(18,3)  NULL,
    invoice_net_aed           DECIMAL(18,4)  NOT NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (export_inv_no),
    KEY idx_xpt_month (reporting_month),
    CONSTRAINT fk_xpt_party FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 10. Export Lines (Detail, 0% Zero-Rated VAT)
CREATE TABLE IF NOT EXISTS export_lines (
    export_line_id            VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    export_inv_no             VARCHAR(80)    NOT NULL,
    customer_party_id         VARCHAR(32)    NOT NULL,
    destination_country       VARCHAR(64)    NOT NULL,
    destination_city          VARCHAR(80)    NULL,
    customer_tax_token        VARCHAR(64)    NULL,
    inv_date                  DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    item_description          VARCHAR(255)   NULL,
    product_category          VARCHAR(100)   NULL,
    steel_grade               VARCHAR(80)    NULL,
    qty_pcs                   DECIMAL(18,2)  NULL,
    qty_mt_raw                DECIMAL(18,3)  NULL,
    qty_mt_clean              DECIMAL(18,3)  NULL,
    effective_price_per_mt_aed DECIMAL(18,4) NULL,
    net_amount_aed            DECIMAL(18,4)  NOT NULL,
    vat_amount_aed            DECIMAL(18,4)  NOT NULL DEFAULT 0.0000,
    gross_amount_aed          DECIMAL(18,4)  NOT NULL,
    anomaly_flag              VARCHAR(120)   NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (export_line_id),
    KEY idx_xptl_month (reporting_month),
    CONSTRAINT fk_xptl_hdr FOREIGN KEY (export_inv_no) REFERENCES export_invoices(export_inv_no),
    CONSTRAINT fk_xptl_party FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 11. Import Contracts (Header)
CREATE TABLE IF NOT EXISTS import_contracts (
    contract_key              VARCHAR(80)    NOT NULL,
    supplier_party_id         VARCHAR(32)    NOT NULL,
    origin_country            VARCHAR(64)    NULL,
    contract_date             DATE           NULL,
    primary_item_family       VARCHAR(100)   NULL,
    shipment_count            INT            NOT NULL,
    total_qty_mt              DECIMAL(18,3)  NULL,
    contract_value_usd        DECIMAL(18,4)  NOT NULL,
    contract_value_aed_peg    DECIMAL(18,4)  NOT NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (contract_key),
    CONSTRAINT fk_impc_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 12. Import Shipments (Physical Stock vs. Open Orders)
CREATE TABLE IF NOT EXISTS import_shipments (
    import_shipment_id        VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    contract_key              VARCHAR(80)    NOT NULL,
    contract_date             DATE           NULL,
    supplier_party_id         VARCHAR(32)    NOT NULL,
    origin_country            VARCHAR(64)    NULL,
    mill_inv_no               VARCHAR(80)    NULL,
    inv_date                  DATE           NULL,
    reporting_month           DATE           NULL,
    item_description          VARCHAR(255)   NULL,
    product_category          VARCHAR(100)   NULL,
    qty_mt                    DECIMAL(18,3)  NULL,
    unit_price_per_mt_usd     DECIMAL(18,4)  NULL,
    inv_value_usd             DECIMAL(18,4)  NOT NULL,
    inv_value_aed_peg         DECIMAL(18,4)  NOT NULL,
    cargo_status              VARCHAR(40)    NOT NULL,
    received_date             DATE           NULL,
    stock_disposition_tag     VARCHAR(64)    NULL,
    cleaning_note             VARCHAR(255)   NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (import_shipment_id),
    CONSTRAINT fk_imps_contract FOREIGN KEY (contract_key) REFERENCES import_contracts(contract_key),
    CONSTRAINT fk_imps_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 13. Import Payments (USD Wire Tranches)
CREATE TABLE IF NOT EXISTS import_payments (
    import_payment_id         VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    contract_key              VARCHAR(80)    NOT NULL,
    supplier_party_id         VARCHAR(32)    NOT NULL,
    payment_date              DATE           NULL,
    reporting_month           DATE           NULL,
    payment_type              VARCHAR(40)    NULL,
    payment_usd               DECIMAL(18,4)  NOT NULL,
    payment_aed_peg           DECIMAL(18,4)  NOT NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (import_payment_id),
    CONSTRAINT fk_impp_contract FOREIGN KEY (contract_key) REFERENCES import_contracts(contract_key),
    CONSTRAINT fk_impp_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 14. Service Invoices (Header)
CREATE TABLE IF NOT EXISTS service_invoices (
    service_invoice_id            VARCHAR(64)    NOT NULL,
    vendor_party_id               VARCHAR(32)    NOT NULL,
    service_inv_no                VARCHAR(80)    NOT NULL,
    vendor_emirate                VARCHAR(64)    NULL,
    inv_date                      DATE           NOT NULL,
    reporting_month               DATE           NOT NULL,
    line_count                    INT            NOT NULL,
    invoice_raw_net_aed           DECIMAL(18,4)  NOT NULL,
    invoice_opex_net_aed          DECIMAL(18,4)  NOT NULL,
    invoice_passthrough_base_aed  DECIMAL(18,4)  NOT NULL,
    invoice_capex_net_aed         DECIMAL(18,4)  NOT NULL,
    invoice_vat_aed               DECIMAL(18,4)  NOT NULL,
    invoice_raw_gross_aed         DECIMAL(18,4)  NOT NULL,
    _batch_id                     VARCHAR(64)    NOT NULL,
    PRIMARY KEY (service_invoice_id),
    CONSTRAINT fk_svch_party FOREIGN KEY (vendor_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 15. Service Lines (OpEx vs. Pass-Through vs. CapEx)
CREATE TABLE IF NOT EXISTS service_lines (
    service_line_id           VARCHAR(64)    NOT NULL,
    service_invoice_id        VARCHAR(64)    NOT NULL,
    source_excel_row          INT            NOT NULL,
    vendor_party_id           VARCHAR(32)    NOT NULL,
    vendor_emirate            VARCHAR(64)    NULL,
    service_inv_no            VARCHAR(80)    NOT NULL,
    inv_date                  DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    linked_doc_ref            VARCHAR(80)    NULL,
    service_category          VARCHAR(100)   NULL,
    accounting_treatment      VARCHAR(64)    NOT NULL,
    raw_net_amount_aed        DECIMAL(18,4)  NOT NULL,
    opex_net_aed              DECIMAL(18,4)  NOT NULL,
    passthrough_cargo_base_aed DECIMAL(18,4) NOT NULL,
    capex_net_aed             DECIMAL(18,4)  NOT NULL,
    vat_amount_aed            DECIMAL(18,4)  NOT NULL,
    raw_gross_amount_aed      DECIMAL(18,4)  NOT NULL,
    cleaning_note             VARCHAR(255)   NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (service_line_id),
    CONSTRAINT fk_svcl_hdr FOREIGN KEY (service_invoice_id) REFERENCES service_invoices(service_invoice_id),
    CONSTRAINT fk_svcl_party FOREIGN KEY (vendor_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 16. Operating Expenses
CREATE TABLE IF NOT EXISTS operating_expenses (
    expense_id                VARCHAR(64)    NOT NULL,
    source_sr_no              VARCHAR(40)    NULL,
    source_excel_row          INT            NOT NULL,
    expense_category          VARCHAR(100)   NOT NULL,
    payee_anonymized_id       VARCHAR(64)    NULL,
    vendor_party_id           VARCHAR(32)    NULL,
    voucher_no                VARCHAR(80)    NULL,
    expense_date              DATE           NOT NULL,
    reporting_month           DATE           NOT NULL,
    payment_date              DATE           NULL,
    payment_method            VARCHAR(40)    NULL,
    payment_status            VARCHAR(40)    NULL,
    amount_aed                DECIMAL(18,4)  NOT NULL,
    is_suspected_duplicate_key TINYINT(1)    NOT NULL DEFAULT 0,
    cleaning_note             VARCHAR(255)   NULL,
    _batch_id                 VARCHAR(64)    NOT NULL,
    PRIMARY KEY (expense_id),
    KEY idx_opex_month (reporting_month),
    CONSTRAINT fk_opex_party FOREIGN KEY (vendor_party_id) REFERENCES dim_counterparties(party_id)
) ENGINE=InnoDB;

-- 17. Accounts Receivable 2025 (Domestic Sub-Ledger)
CREATE TABLE IF NOT EXISTS receivables_2025 (
    ar_line_id                    VARCHAR(64)    NOT NULL,
    source_excel_row              INT            NOT NULL,
    customer_party_id             VARCHAR(32)    NOT NULL,
    sales_inv_no                  VARCHAR(80)    NOT NULL,
    inv_date                      DATE           NULL,
    payment_terms_days            INT            NULL,
    due_date                      DATE           NULL,
    billed_gross_tranche_aed      DECIMAL(18,4)  NOT NULL,
    received_posted_aed           DECIMAL(18,4)  NOT NULL,
    receipt_date                  DATE           NULL,
    cheque_token                  VARCHAR(64)    NULL,
    raw_status_flag               VARCHAR(40)    NULL,
    reconciled_collection_status  VARCHAR(64)    NOT NULL,
    source_stock_tag              VARCHAR(64)    NULL,
    invoice_outstanding_posted_aed DECIMAL(18,4) NOT NULL,
    cleaning_note                 VARCHAR(255)   NULL,
    _batch_id                     VARCHAR(64)    NOT NULL,
    PRIMARY KEY (ar_line_id),
    CONSTRAINT fk_ar_party FOREIGN KEY (customer_party_id) REFERENCES dim_counterparties(party_id),
    CONSTRAINT fk_ar_doc FOREIGN KEY (sales_inv_no) REFERENCES domestic_sales_documents(document_no)
) ENGINE=InnoDB;

-- 18. Accounts Payable 2025 (Domestic Sub-Ledger)
CREATE TABLE IF NOT EXISTS payables_2025 (
    ap_line_id                    VARCHAR(64)    NOT NULL,
    source_excel_row              INT            NOT NULL,
    source_ledger                 VARCHAR(40)    NOT NULL,
    supplier_party_id             VARCHAR(32)    NOT NULL,
    supplier_inv_no               VARCHAR(80)    NOT NULL,
    linked_purchase_invoice_id    VARCHAR(64)    NULL,
    linked_service_invoice_id     VARCHAR(64)    NULL,
    inv_date                      DATE           NULL,
    pdc_credit_days               INT            NULL,
    due_date                      DATE           NULL,
    billed_net_of_cn_aed          DECIMAL(18,4)  NOT NULL,
    paid_posted_aed               DECIMAL(18,4)  NOT NULL,
    paid_reconciled_aed           DECIMAL(18,4)  NOT NULL,
    payment_method                VARCHAR(40)    NULL,
    cheque_token                  VARCHAR(64)    NULL,
    cheque_date                   DATE           NULL,
    raw_status_flag               VARCHAR(40)    NULL,
    deal_allocation_tag           VARCHAR(64)    NULL,
    invoice_balance_reconciled_aed DECIMAL(18,4) NOT NULL,
    reconciled_payment_status     VARCHAR(64)    NOT NULL,
    cleaning_note                 VARCHAR(255)   NULL,
    _batch_id                     VARCHAR(64)    NOT NULL,
    PRIMARY KEY (ap_line_id),
    CONSTRAINT fk_ap_party FOREIGN KEY (supplier_party_id) REFERENCES dim_counterparties(party_id),
    CONSTRAINT fk_ap_pur FOREIGN KEY (linked_purchase_invoice_id) REFERENCES purchase_invoices(purchase_invoice_id),
    CONSTRAINT fk_ap_svc FOREIGN KEY (linked_service_invoice_id) REFERENCES service_invoices(service_invoice_id)
) ENGINE=InnoDB;
