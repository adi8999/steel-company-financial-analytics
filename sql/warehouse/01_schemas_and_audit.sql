-- =============================================================================
-- Steel Company Business & Financial Analytics (UAE)
-- Layer 0: Multi-Schema Creation & Audit / Observability Database (`steel_audit`)
-- =============================================================================
-- Additive design: NEVER drops or modifies existing `steel_company_analytics`.
-- Target Engine: MySQL 8.0+ / 26.10.0 (InnoDB, utf8mb4_0900_ai_ci)
-- =============================================================================

CREATE DATABASE IF NOT EXISTS steel_stg
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE DATABASE IF NOT EXISTS steel_core
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE DATABASE IF NOT EXISTS steel_dw
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE DATABASE IF NOT EXISTS steel_mart
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE DATABASE IF NOT EXISTS steel_audit
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

USE steel_audit;

-- 1. ETL Batch Run Ledger (idempotency & observability)
CREATE TABLE IF NOT EXISTS etl_batch_runs (
    batch_id             VARCHAR(64)     NOT NULL,
    pipeline_name        VARCHAR(100)    NOT NULL DEFAULT 'steel_layered_warehouse_etl',
    engine_mode          VARCHAR(20)     NOT NULL,
    source_workbook      VARCHAR(255)    NOT NULL,
    source_sha256        CHAR(64)        NOT NULL,
    run_started_at       DATETIME(3)     NOT NULL,
    run_finished_at      DATETIME(3)     NULL,
    status               ENUM('RUNNING','PASS','FAILED_RECON_GATE','FAILED_ERROR') NOT NULL DEFAULT 'RUNNING',
    stg_rows_loaded      INT             NOT NULL DEFAULT 0,
    quarantined_rows     INT             NOT NULL DEFAULT 0,
    core_rows_loaded     INT             NOT NULL DEFAULT 0,
    dw_rows_loaded       INT             NOT NULL DEFAULT 0,
    mart_swapped         TINYINT(1)      NOT NULL DEFAULT 0,
    checks_total         INT             NOT NULL DEFAULT 0,
    checks_passed        INT             NOT NULL DEFAULT 0,
    checks_failed        INT             NOT NULL DEFAULT 0,
    error_message        TEXT            NULL,
    PRIMARY KEY (batch_id),
    KEY idx_batch_status_time (status, run_started_at),
    KEY idx_batch_sha256 (source_sha256)
) ENGINE=InnoDB;

-- 2. Source File Lineage & Sheet Hash Manifest
CREATE TABLE IF NOT EXISTS etl_source_manifests (
    manifest_id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    batch_id             VARCHAR(64)     NOT NULL,
    sheet_name           VARCHAR(80)     NOT NULL,
    raw_max_row          INT             NOT NULL,
    raw_max_col          INT             NOT NULL,
    raw_non_empty_rows   INT             NOT NULL,
    staged_data_rows     INT             NOT NULL,
    sheet_payload_sha256 CHAR(64)        NOT NULL,
    captured_at          DATETIME(3)     NOT NULL,
    PRIMARY KEY (manifest_id),
    UNIQUE KEY uq_manifest_batch_sheet (batch_id, sheet_name),
    CONSTRAINT fk_manifest_batch FOREIGN KEY (batch_id) REFERENCES etl_batch_runs(batch_id)
) ENGINE=InnoDB;

-- 3. Row-Level Error Quarantine Table (zero silent drops)
CREATE TABLE IF NOT EXISTS etl_quarantine_rows (
    quarantine_id        VARCHAR(96)     NOT NULL, -- deterministic hash(batch_id|sheet|row|rule_id) for idempotency
    batch_id             VARCHAR(64)     NOT NULL,
    source_sheet         VARCHAR(80)     NOT NULL,
    source_row_num       INT             NOT NULL,
    rule_id              VARCHAR(40)     NOT NULL,
    severity             ENUM('INFO_EXCLUDED','WARN_REVIEW','HIGH_INVALID','CRITICAL_DUPLICATE') NOT NULL,
    failure_reason       VARCHAR(500)    NOT NULL,
    raw_payload_json     JSON            NOT NULL,
    is_resolved          TINYINT(1)      NOT NULL DEFAULT 0,
    quarantined_at       DATETIME(3)     NOT NULL,
    PRIMARY KEY (quarantine_id),
    KEY idx_quar_batch_sheet (batch_id, source_sheet),
    KEY idx_quar_rule_sev (rule_id, severity),
    CONSTRAINT fk_quar_batch FOREIGN KEY (batch_id) REFERENCES etl_batch_runs(batch_id)
) ENGINE=InnoDB;

-- 4. Automated Reconciliation Results (28 Checks)
CREATE TABLE IF NOT EXISTS etl_reconciliation_results (
    recon_id             VARCHAR(96)     NOT NULL, -- deterministic batch_id|check_id
    batch_id             VARCHAR(64)     NOT NULL,
    check_id             VARCHAR(16)     NOT NULL, -- R01..R28
    check_category       VARCHAR(50)     NOT NULL,
    check_name           VARCHAR(160)    NOT NULL,
    criticality          ENUM('CRITICAL','WARNING','INFO') NOT NULL DEFAULT 'CRITICAL',
    source_value         VARCHAR(64)     NOT NULL,
    target_value         VARCHAR(64)     NOT NULL,
    variance_value       VARCHAR(64)     NOT NULL,
    tolerance_value      VARCHAR(32)     NOT NULL DEFAULT '0.00',
    status               ENUM('PASS','FAIL','WARN') NOT NULL,
    details              VARCHAR(500)    NULL,
    checked_at           DATETIME(3)     NOT NULL,
    PRIMARY KEY (recon_id),
    UNIQUE KEY uq_recon_batch_check (batch_id, check_id),
    KEY idx_recon_status (status, criticality),
    CONSTRAINT fk_recon_batch FOREIGN KEY (batch_id) REFERENCES etl_batch_runs(batch_id)
) ENGINE=InnoDB;

-- 5. Step-Level Timing & Row Metrics
CREATE TABLE IF NOT EXISTS etl_step_metrics (
    step_metric_id       VARCHAR(96)     NOT NULL,
    batch_id             VARCHAR(64)     NOT NULL,
    step_name            VARCHAR(80)     NOT NULL,
    rows_in              INT             NOT NULL DEFAULT 0,
    rows_out             INT             NOT NULL DEFAULT 0,
    rows_quarantined     INT             NOT NULL DEFAULT 0,
    duration_ms          INT             NOT NULL DEFAULT 0,
    step_status          ENUM('PASS','SKIPPED','FAIL') NOT NULL,
    recorded_at          DATETIME(3)     NOT NULL,
    PRIMARY KEY (step_metric_id),
    CONSTRAINT fk_step_batch FOREIGN KEY (batch_id) REFERENCES etl_batch_runs(batch_id)
) ENGINE=InnoDB;
