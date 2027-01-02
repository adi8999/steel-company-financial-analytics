-- =============================================================================
-- Steel Company Business & Financial Analytics (UAE)
-- Layer 3: 7-Table Star Schema + Config Rules (`steel_dw`)
-- =============================================================================
-- Production Invariants:
--   1. Every dimension carries SK = -1 ('UNKNOWN / UNASSIGNED') fallback row
--      so INNER/LEFT joins in Power BI never lose fact dollars or tonnage.
--   2. SCD Type 2 (`valid_from`, `valid_to`, `is_current`, `row_hash`) tracks
--      historical role/tier/emirate/category changes on Counterparty & Product.
--   3. Physical Stock (`IN STOCK JAN-26`) and Open Purchase Orders (`OPEN_ORDER`)
--      are strictly separated inside `fact_procurement_unified`.
--   4. All monetary values use DECIMAL(18,4); weights use DECIMAL(18,3).
-- =============================================================================

USE steel_dw;

-- Config table: centralized business rules & thresholds (read by SQL & DAX)
CREATE TABLE IF NOT EXISTS dw_config_rules (
    rule_key             VARCHAR(64)    NOT NULL,
    rule_value_num       DECIMAL(18,6)  NULL,
    rule_value_text      VARCHAR(120)   NULL,
    rule_description     VARCHAR(300)   NOT NULL,
    effective_from       DATE           NOT NULL,
    _updated_at          DATETIME(3)    NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (rule_key)
) ENGINE=InnoDB;

INSERT INTO dw_config_rules (rule_key, rule_value_num, rule_value_text, rule_description, effective_from) VALUES
    ('vat_rate_pct',              5.000000,   NULL,          'Standard UAE Output/Input VAT rate (%)',                   '2018-01-01'),
    ('usd_aed_peg',               3.672500,   NULL,          'Official UAE Central Bank fixed USD->AED conversion peg',  '1997-11-22'),
    ('concentration_warn_pct',   50.000000,   NULL,          'Top-5 customer/supplier share concentration alert (%)',    '2025-01-01'),
    ('partial_cutoff_date',       NULL,       '2026-09-15',  'Last recorded date inside partial month 2026-09*',         '2026-09-15'),
    ('aging_as_of_date',          NULL,       '2026-09-15',  'AR/AP aging reference date (2025 domestic sub-ledgers)',   '2026-09-15'),
    ('reconciliation_tol_aed',    0.050000,   NULL,          'Max rounding tolerance (AED) for sub-cent 5% VAT checks',  '2025-01-01')
ON DUPLICATE KEY UPDATE
    rule_value_num = VALUES(rule_value_num),
    rule_value_text = VALUES(rule_value_text),
    rule_description = VALUES(rule_description);

-- ── 1. DIM_CALENDAR (Continuous Date Dimension; Mark as Date Table in PBI) ──
CREATE TABLE IF NOT EXISTS dim_calendar (
    date_sk              INT            NOT NULL, -- YYYYMMDD integer key; -1 = Unknown
    calendar_date        DATE           NULL,
    year_num             INT            NULL,
    quarter_num          INT            NULL,
    quarter_label        VARCHAR(16)    NOT NULL,
    month_num            INT            NULL,
    month_name           VARCHAR(16)    NULL,
    year_month           CHAR(7)        NOT NULL,
    month_label          VARCHAR(16)    NOT NULL,
    is_partial_month     TINYINT(1)     NOT NULL DEFAULT 0,
    is_matched_yoy_month TINYINT(1)     NOT NULL DEFAULT 0,
    PRIMARY KEY (date_sk),
    UNIQUE KEY uq_dim_cal_date (calendar_date),
    KEY idx_dim_cal_ym (year_month)
) ENGINE=InnoDB;

INSERT INTO dim_calendar (date_sk, calendar_date, year_num, quarter_num, quarter_label, month_num, month_name, year_month, month_label, is_partial_month, is_matched_yoy_month)
VALUES (-1, NULL, NULL, NULL, 'UNKNOWN', NULL, 'Unknown', '0000-00', 'Unknown', 0, 0)
ON DUPLICATE KEY UPDATE quarter_label = 'UNKNOWN';

-- ── 2. DIM_COUNTERPARTY (SCD Type 2) ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_counterparty (
    counterparty_sk      BIGINT         NOT NULL AUTO_INCREMENT,
    party_id             VARCHAR(32)    NOT NULL,
    party_display_name   VARCHAR(180)   NOT NULL,
    primary_role         VARCHAR(64)    NOT NULL,
    country              VARCHAR(64)    NOT NULL,
    uae_emirate          VARCHAR(64)    NULL,
    is_customer          TINYINT(1)     NOT NULL DEFAULT 0,
    is_supplier          TINYINT(1)     NOT NULL DEFAULT 0,
    is_dual_role_trader  TINYINT(1)     NOT NULL DEFAULT 0,
    row_hash             CHAR(64)       NOT NULL,
    valid_from           DATE           NOT NULL,
    valid_to             DATE           NOT NULL DEFAULT '9999-12-31',
    is_current           TINYINT(1)     NOT NULL DEFAULT 1,
    PRIMARY KEY (counterparty_sk),
    UNIQUE KEY uq_cp_scd2_version (party_id, valid_from),
    KEY idx_cp_current (party_id, is_current)
) ENGINE=InnoDB;

INSERT INTO dim_counterparty (counterparty_sk, party_id, party_display_name, primary_role, country, uae_emirate, is_customer, is_supplier, is_dual_role_trader, row_hash, valid_from, valid_to, is_current)
VALUES (-1, 'UNKNOWN', 'Unknown / Unassigned Party', 'UNKNOWN', 'UNKNOWN', 'UNKNOWN', 0, 0, 0, REPEAT('0',64), '1900-01-01', '9999-12-31', 1)
ON DUPLICATE KEY UPDATE party_display_name = 'Unknown / Unassigned Party';

-- ── 3. DIM_PRODUCT_CATEGORY (SCD Type 2) ────────────────────────────────────
CREATE TABLE IF NOT EXISTS dim_product_category (
    product_sk           BIGINT         NOT NULL AUTO_INCREMENT,
    product_nk           VARCHAR(180)   NOT NULL, -- product_category|steel_grade
    product_category     VARCHAR(100)   NOT NULL,
    steel_grade          VARCHAR(80)    NOT NULL,
    product_family       VARCHAR(64)    NOT NULL,
    row_hash             CHAR(64)       NOT NULL,
    valid_from           DATE           NOT NULL,
    valid_to             DATE           NOT NULL DEFAULT '9999-12-31',
    is_current           TINYINT(1)     NOT NULL DEFAULT 1,
    PRIMARY KEY (product_sk),
    UNIQUE KEY uq_prod_scd2_version (product_nk, valid_from),
    KEY idx_prod_current (product_nk, is_current)
) ENGINE=InnoDB;

INSERT INTO dim_product_category (product_sk, product_nk, product_category, steel_grade, product_family, row_hash, valid_from, valid_to, is_current)
VALUES (-1, 'UNKNOWN|UNKNOWN', 'Unspecified / Summary Line', 'Unspecified', 'UNKNOWN', REPEAT('0',64), '1900-01-01', '9999-12-31', 1)
ON DUPLICATE KEY UPDATE product_category = 'Unspecified / Summary Line';

-- ── 4. FACT_SALES_UNIFIED ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fact_sales_unified (
    sales_fact_id        VARCHAR(80)    NOT NULL,
    date_sk              INT            NOT NULL DEFAULT -1,
    counterparty_sk      BIGINT         NOT NULL DEFAULT -1,
    product_sk           BIGINT         NOT NULL DEFAULT -1,
    document_no          VARCHAR(80)    NOT NULL,
    sales_stream         VARCHAR(48)    NOT NULL, -- TAX_INVOICE | DELIVERY_NOTE | SALES_CN | EXPORT_0PCT
    market_type          VARCHAR(24)    NOT NULL, -- DOMESTIC_UAE | EXPORT_GCC
    destination_country  VARCHAR(64)    NOT NULL,
    uae_emirate          VARCHAR(64)    NULL,
    vat_rate_pct         DECIMAL(10,6)  NOT NULL,
    qty_mt               DECIMAL(18,3)  NULL,
    net_amount_aed       DECIMAL(18,4)  NOT NULL,
    vat_amount_aed       DECIMAL(18,4)  NOT NULL,
    gross_amount_aed     DECIMAL(18,4)  NOT NULL,
    is_suspected_dup_key TINYINT(1)     NOT NULL DEFAULT 0,
    _batch_id            VARCHAR(64)    NOT NULL,
    PRIMARY KEY (sales_fact_id),
    KEY idx_fs_date (date_sk),
    KEY idx_fs_cp (counterparty_sk),
    KEY idx_fs_prod (product_sk),
    CONSTRAINT fk_fs_date FOREIGN KEY (date_sk) REFERENCES dim_calendar(date_sk),
    CONSTRAINT fk_fs_cp FOREIGN KEY (counterparty_sk) REFERENCES dim_counterparty(counterparty_sk),
    CONSTRAINT fk_fs_prod FOREIGN KEY (product_sk) REFERENCES dim_product_category(product_sk)
) ENGINE=InnoDB;

-- ── 5. FACT_PROCUREMENT_UNIFIED (Physical Stock ≠ Open POs!) ────────────────
CREATE TABLE IF NOT EXISTS fact_procurement_unified (
    procurement_fact_id  VARCHAR(80)    NOT NULL,
    date_sk              INT            NOT NULL DEFAULT -1,
    counterparty_sk      BIGINT         NOT NULL DEFAULT -1,
    product_sk           BIGINT         NOT NULL DEFAULT -1,
    document_no          VARCHAR(80)    NOT NULL,
    procurement_stream   VARCHAR(48)    NOT NULL, -- LOCAL_PURCHASE | PURCHASE_CN | OVERSEAS_IMPORT
    inventory_bucket     VARCHAR(48)    NOT NULL, -- PHYSICAL_STOCK | OPEN_ORDER | SOLD | LOCAL_AED | RECEIVED_UNSPECIFIED
    cargo_status         VARCHAR(40)    NOT NULL,
    origin_country       VARCHAR(64)    NOT NULL,
    original_currency    CHAR(3)        NOT NULL,
    qty_mt               DECIMAL(18,3)  NULL,
    amount_usd           DECIMAL(18,4)  NULL,
    net_amount_aed       DECIMAL(18,4)  NOT NULL,
    vat_amount_aed       DECIMAL(18,4)  NOT NULL,
    gross_amount_aed     DECIMAL(18,4)  NOT NULL,
    _batch_id            VARCHAR(64)    NOT NULL,
    PRIMARY KEY (procurement_fact_id),
    KEY idx_fp_date (date_sk),
    KEY idx_fp_cp (counterparty_sk),
    KEY idx_fp_bucket (inventory_bucket),
    CONSTRAINT fk_fp_date FOREIGN KEY (date_sk) REFERENCES dim_calendar(date_sk),
    CONSTRAINT fk_fp_cp FOREIGN KEY (counterparty_sk) REFERENCES dim_counterparty(counterparty_sk),
    CONSTRAINT fk_fp_prod FOREIGN KEY (product_sk) REFERENCES dim_product_category(product_sk)
) ENGINE=InnoDB;

-- ── 6. FACT_EXPENSES_UNIFIED (OpEx ≠ Pass-Through ≠ CapEx!) ─────────────────
CREATE TABLE IF NOT EXISTS fact_expenses_unified (
    expense_fact_id          VARCHAR(80)   NOT NULL,
    date_sk                  INT           NOT NULL DEFAULT -1,
    counterparty_sk          BIGINT        NOT NULL DEFAULT -1,
    document_no              VARCHAR(80)   NULL,
    cost_stream              VARCHAR(40)   NOT NULL, -- DIRECT_OPEX | LOGISTICS_SERVICES
    expense_category         VARCHAR(100)  NOT NULL,
    accounting_treatment     VARCHAR(48)   NOT NULL, -- VERIFIED_OPEX | PASSTHROUGH_EXCLUDED | CAPEX_EXCLUDED
    verified_opex_aed        DECIMAL(18,4) NOT NULL,
    passthrough_excluded_aed DECIMAL(18,4) NOT NULL,
    capex_excluded_aed       DECIMAL(18,4) NOT NULL,
    raw_net_aed              DECIMAL(18,4) NOT NULL,
    _batch_id                VARCHAR(64)   NOT NULL,
    PRIMARY KEY (expense_fact_id),
    KEY idx_fe_date (date_sk),
    KEY idx_fe_cp (counterparty_sk),
    CONSTRAINT fk_fe_date FOREIGN KEY (date_sk) REFERENCES dim_calendar(date_sk),
    CONSTRAINT fk_fe_cp FOREIGN KEY (counterparty_sk) REFERENCES dim_counterparty(counterparty_sk)
) ENGINE=InnoDB;

-- ── 7. FACT_PAYMENTS_AND_BALANCES (AR/AP 2025 + Import Wires) ───────────────
CREATE TABLE IF NOT EXISTS fact_payments_and_balances (
    balance_fact_id      VARCHAR(80)    NOT NULL,
    date_sk              INT            NOT NULL DEFAULT -1,
    due_date_sk          INT            NOT NULL DEFAULT -1,
    counterparty_sk      BIGINT         NOT NULL DEFAULT -1,
    ledger_type          VARCHAR(40)    NOT NULL, -- AR_2025_DOMESTIC | AP_2025_DOMESTIC | IMPORT_WIRE_USD
    document_no          VARCHAR(80)    NOT NULL,
    status_clean         VARCHAR(64)    NOT NULL,
    aging_bucket         VARCHAR(32)    NOT NULL, -- NOT_YET_DUE | 0_30 | 31_60 | 61_90 | OVER_90 | SETTLED
    days_past_due        INT            NULL,
    billed_aed           DECIMAL(18,4)  NOT NULL,
    settled_aed          DECIMAL(18,4)  NOT NULL,
    outstanding_aed      DECIMAL(18,4)  NOT NULL,
    payment_usd          DECIMAL(18,4)  NULL,
    _batch_id            VARCHAR(64)    NOT NULL,
    PRIMARY KEY (balance_fact_id),
    KEY idx_fb_date (date_sk),
    KEY idx_fb_cp (counterparty_sk),
    KEY idx_fb_ledger (ledger_type, aging_bucket),
    CONSTRAINT fk_fb_date FOREIGN KEY (date_sk) REFERENCES dim_calendar(date_sk),
    CONSTRAINT fk_fb_due FOREIGN KEY (due_date_sk) REFERENCES dim_calendar(date_sk),
    CONSTRAINT fk_fb_cp FOREIGN KEY (counterparty_sk) REFERENCES dim_counterparty(counterparty_sk)
) ENGINE=InnoDB;
