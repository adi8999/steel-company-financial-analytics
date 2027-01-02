.PHONY: etl etl-mysql test recon check-privacy clean-tmp help

PYTHON := .venv/bin/python

help:
	@echo "Steel Company Analytics — Production Commands"
	@echo "  make etl           Run Decimal-only layered ETL -> SQLite warehouse + 28 recon checks"
	@echo "  make etl-mysql     Show MySQL layered DDL execution order (requires live MySQL + pymysql)"
	@echo "  make recon         Display latest 28-check reconciliation report (local gitignored)"
	@echo "  make test          Run full pytest suite (existing + warehouse ETL tests)"
	@echo "  make check-privacy Run privacy & public-safety audit"
	@echo "  make clean-tmp     Remove temporary __pycache__ / pytest caches"

etl:
	$(PYTHON) -m etl.runner --engine sqlite

etl-mysql:
	$(PYTHON) -m etl.runner --engine mysql
	@echo "Execute in order: sql/warehouse/01_schemas_and_audit.sql -> 02_stg_tables.sql -> 03_core_18_tables.sql -> 04_dw_star_schema_scd2.sql -> 05_mart_atomic_swap.sql"

recon:
	@cat data/internal/warehouse/reconciliation_report_28.md

test:
	$(PYTHON) -m pytest -v

check-privacy:
	$(PYTHON) scripts/09_final_privacy_and_integrity_audit.py

clean-tmp:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
