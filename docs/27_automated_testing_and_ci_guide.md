# Phase 7 — Automated Testing, Quality Assurance & CI/CD Guide

> **Test Suite Directory:** [`tests/`](../tests/) (`16` automated `pytest` modules covering `200+` underlying assertions)  
> **GitHub Actions CI Workflow:** [`.github/workflows/ci_analytics_qa.yml`](../.github/workflows/ci_analytics_qa.yml)

---

## 1. Test Architecture Overview

Every analytical layer of the platform is guarded by automated, repeatable tests that run locally in ~6 seconds and on every GitHub push/PR without requiring confidential raw files:

| Test Module | Coverage Scope | Key Assertions Verified |
| :--- | :--- | :--- |
| [`tests/test_etl_and_data_quality.py`](../tests/test_etl_and_data_quality.py) | Phase 1 ETL, Schema, Dates, Nulls & Lineage | `121/121` checks across `18` tables (`1,595` rows); **negative unit tests** proving corrupted DataFrames (duplicate PKs, malformed dates `2025-15-99`, inverted `due_date < inv_date`, critical NULLs, non-numeric strings) are actively rejected; `39`-file SHA-256 manifest & `23`-rule zero-silent-discard lineage audit |
| [`tests/test_financial_kpis_and_sql.py`](../tests/test_financial_kpis_and_sql.py) | Phase 2 MySQL / SQLite Views, FKs & Accounting Guardrails | All `18` tables + `5` analytical views exist; `vw_monthly_financial_timeseries` conserves exact Net Sales (`19,767,273.22`), 5% VAT (`698,807.28`), Gross Sales (`20,466,080.50`), Procurement (`24,812,447.51`), and Verified OpEx (`761,262.82`); `IN STOCK JAN-26` strictly separated from `OPEN_ORDER`; `Q22` returns `NULL` for unavailable Gross/Net Profit; **`33` live MySQL 26.10.0 CSV exports match SQLite (`0` variances)** |
| [`tests/test_forecasting_and_anomalies.py`](../tests/test_forecasting_and_anomalies.py) | Phase 4 Forecasting & Phase 6 Anomaly Detection | Strict chronological walk-forward splits (`train_end_month < test_month` on `100%` of backtest rows); partial `2026-09` excluded from fitting (`origin == 2026-08`); every target benchmarked vs. `Naive_Last_Value`; monotonic non-negative `80%`/`95%` prediction bands; `0` fabricated profit/cash-flow targets; `14` explainable risk signals with **`0` fraud labels** |
| [`tests/test_dashboard_and_reconciliation.py`](../tests/test_dashboard_and_reconciliation.py) | Phase 5 12-Page Dashboard, Simulators & Confidentiality | `60/60` forecast rows inside `dashboard/interactive_powerbi_preview.html` match `reports/forecasts/financial_forecasts_3m_6m_12m.csv` (`0.00` drift); **Node.js VM executes all `12` dashboard pages**, all `5` forecast targets x `3` horizons, 5-lever What-If simulator, Global Search, Dark Mode & filters (`0` JS errors, `0` `NaN`/`undefined`); `28/28` 4-layer reconciliation & `135`-pattern zero-leak privacy audit |

---

## 2. How to Run All Tests Locally

```bash
source .venv/bin/activate

# 1. Run full pytest suite (Python + SQLite + MySQL parity + Node.js 12-Page Dashboard VM)
python -m pytest -v

# 2. Run Phase 1 ETL & 121-check Data Quality Validator
python scripts/13_advanced_etl_pipeline.py

# 3. Run 28-check Cross-Layer Financial Reconciliation & 135-Pattern Privacy Audit
python scripts/10_cross_layer_kpi_reconciliation.py
python scripts/09_final_privacy_and_integrity_audit.py
```
