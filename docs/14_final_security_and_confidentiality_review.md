# Phase 1 — Final Security, Privacy & Confidentiality Review

> [!NOTE]
> **Option B — Public-Safe Portfolio Edition:** All monetary (AED/USD) and weight (MT) figures in this public report are uniformly scaled generalized portfolio figures (not exact company financials) and transaction dates are generalized to `YYYY-MM` to prevent indirect re-identification. All percentages, growth rates, concentration ratios, Gini/HHI indices, and analytical conclusions match the verified private source analysis.


**Project:** End-to-End Steel Company Business & Financial Performance Analytics  
**Audited Commit (`HEAD`):** `1d19119c5c8505b910aff8b71172deb51f68a63c` (`origin/main`)  
**Scope Inspected:** All `130` tracked files on `origin/main` + all `8` historical commits (`7df66f2` → `1d19119`) + live public HTTP probes (`adi8999.github.io` & `raw.githubusercontent.com`)  
**Source Workbook Integrity:** `data/raw/2-ALL REPORT.xlsx` — **UNCHANGED** (`SHA-256: 27c3e0e441263d1435f9f1f88eeadd0c975d2943db8e3ddbb5aae6f33e1d0ca0`, gitignored, not tracked)

> [!CAUTION]
> **Critical Privacy Principle:** Automated pattern checks confirm that direct identifiers have been removed from `HEAD`, **NOT** that privacy risk is zero. This audit explicitly evaluates both **historical Git commit exposure** and **indirect re-identification risks** from quasi-identifiers (exact dates, weights, and transaction amounts).

---

## 1. Files & Surfaces Inspected

| Surface | Scope Inspected | Inspection Method |
| :--- | :--- | :--- |
| **Tracked Public CSVs & Excel** | `14` cleaned CSVs (`data/processed/`), `18` SQL CSVs (`data/processed/sql_tables/`), `7` Power BI CSVs (`dashboard/powerbi_model/`), `22` SQL result CSVs (`reports/sql_results/`), `9` EDA/audit CSVs (`reports/eda_tables/`), `cleaned_steel_analytics.xlsx` (`15` tabs) | Automated `135`-pattern direct-identifier scanner + generic regex PII sweep + quasi-identifier uniqueness profiling |
| **Database & SQL Artifacts** | `sql/01`–`04` (`schema`, `seed`, `infile`, `analytical`, `validation`) + `data/processed/steel_analytics.db` (`18` tables) | Automated `135`-pattern scan across SQL source + live SQLite table dumps |
| **Dashboard HTML & JavaScript** | `dashboard/interactive_powerbi_preview.html` (`657.2 KB`, embedded JSON payload) + `index.html` + `scripts/07b_*.py` | Automated `135`-pattern scan + live downloaded GitHub Pages HTML scan |
| **Python Notebooks & Scripts** | `notebooks/00_*.ipynb`, `01_*.ipynb`, `scripts/01`–`10` | Automated `135`-pattern scan + credential/secret regex scan |
| **Documentation & Screenshots** | `README.md`, `docs/01`–`13`, `phase3_native_mysql_execution_report.md`, `12` PNG charts/screenshots (`reports/figures/`) | Automated `135`-pattern scan + local path scan + visual review of updated dashboard & anomaly figures |
| **Full Git History (`--all`)** | All `8` commits (`7df66f2`, `2aa9feb`, `4596760`, `5820129`, `815e84a`, `e2ddcdf`, `6f4f0d3`, `1d19119`) | Commit-by-commit tree audit for private files + blob scan across all `135` confidential patterns |
| **Live Public Endpoints** | `adi8999.github.io/...` & `raw.githubusercontent.com/...` | Direct HTTP probes verifying `404 Not Found` on private/raw paths |

---

## 2. Direct Identifier Scan Results (`HEAD` Commit `1d19119`)

| Identifier Category | Patterns / Rules Checked | Matches in `HEAD` (`130` Tracked Files) | Status |
| :--- | :--- | :---: | :---: |
| **Customer & Supplier Legal Names** | `97` tokenized counterparties (`PARTY_001`–`PARTY_097`) + spelling aliases | `0` | **PASS (`HEAD`)** |
| **Cheque Numbers & Payment Refs** | Raw cheque tokens (tokenized to `CHQ_001`–`CHQ_054`) | `0` | **PASS (`HEAD`)** |
| **Tax Registration Numbers (TRN)** | `4` specific tax IDs (`TAX_ID_01`–`04`) + generic 15-digit UAE TRN regex (`100\d{12}`) | `0` | **PASS (`HEAD`)** |
| **Bank Details, IBANs & Personal Tokens** | `23` bank/person/freight tokens + UAE IBAN regex (`AE\d{2}...`) | `0` | **PASS (`HEAD`)** |
| **Raw Invoice & Contract Prefixes** | `9` raw company/mill document prefixes (tokenized to `SAL_INV_xxx`, `IMP_CNT_xx`, etc.) | `0` | **PASS (`HEAD`)** |
| **Emails & Telephone Numbers** | Generic email regex (excl. `root@localhost`) + UAE phone regex (`+971`/`00971`) | `0` | **PASS (`HEAD`)** |
| **Credentials, Keys & `.env` Files** | Private keys, GitHub PATs (`ghp_`), AWS keys (`AKIA`), `.env` files | `0` | **PASS (`HEAD`)** |
| **Local Machine User Paths (`/Users/...`)** | macOS absolute user path regex | **`59` hits across `9` docs** | **NEEDS FIX** |

> [!WARNING]
> **Finding 1 (Medium — Local Machine Path Leak & Broken GitHub Links):** `9` older documentation files (`docs/03`, `04`, `05`, `06`, `07`, `09`, `10`, `11`, and `phase3_native_mysql_execution_report.md`) still contain `59` absolute `file:///Users/...` links. While not company confidential data, these expose the author's local macOS username and render as broken links on GitHub. **Recommended fix:** Convert all `59` links to clean relative repository paths (`../scripts/...`, `../data/processed/...`).

---

## 3. Git History & Public Endpoint Security Audit

### 3.1 Public HTTP Accessibility Verification
All private and raw paths returned **`HTTP 404 Not Found`** on both GitHub Pages and `raw.githubusercontent.com`:
- `data/raw/2-ALL REPORT.xlsx` → **HTTP 404** (never tracked in any commit)
- `data/internal/pii_anonymization_map.csv` → **HTTP 404** (never tracked in any commit)
- `data/internal/party_alias_rules.json` → **HTTP 404** (never tracked in any commit)
- `data/internal/sensitive_audit_tokens.json` → **HTTP 404** (never tracked in any commit)
- `.env` → **HTTP 404** (never tracked in any commit)

### 3.2 Full Git History Forensic Findings (`8` Commits)

| Commit | Date | Private/Raw Files Tracked | Direct Name / Bank / Tax / Cheque Hits | Raw Document / Contract Prefix Hits | Assessment |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `7df66f2` | 2026-12-21 | `0` | `0` | **`112` hits across `46` files** | **EXPOSED IN HISTORY** *(pre-Option A)* |
| `2aa9feb` | 2026-12-21 | `0` | `0` | **`1` hit across `1` file** | **EXPOSED IN HISTORY** *(pre-Option A)* |
| `4596760` | 2026-12-21 | `0` | `0` | **`21` hits across `4` files** | **EXPOSED IN HISTORY** *(pre-Option A)* |
| `5820129` | 2026-12-21 | `0` | `0` | `0` | Clean (Option A applied) |
| `815e84a` | 2026-12-21 | `0` | `0` | `0` | Clean |
| `e2ddcdf` | 2026-12-21 | `0` | `0` | `0` | Clean |
| `6f4f0d3` | 2026-12-21 | `0` | `0` | `0` | Clean |
| `1d19119` | 2026-12-21 | `0` | `0` | `0` | Clean (`HEAD`) |

> [!CAUTION]
> **Finding 2 (High — Historical Commit Exposure of Pre-Anonymization Document Prefixes):** Although `HEAD` (`1d19119`) has `0` direct-identifier matches, the 3 earliest commits (`7df66f2`, `2aa9feb`, `4596760`) remain publicly browsable in GitHub commit history and contain **raw source invoice/contract prefixes** across `46` historical files (which can reveal company/mill initials). Updating files in later commits does **not** erase Git history.  
> **Recommended Remediation (Requires User Approval):** Once final publication decisions are approved, recreate a clean single-commit history using an orphan branch (`git checkout --orphan clean-main`) and force-push to `origin/main` so historical pre-anonymization blobs are no longer reachable from branch history (and optionally contact GitHub Support / recreate repo if full object-garbage-collection certainty is desired).

---

## 4. Indirect Re-Identification Risk Assessment (Quasi-Identifiers)

Removing names and document prefixes prevents **casual** identification, but **exact operational attributes** remain present across public CSVs, SQL seeds (`1,595` rows), the SQLite mirror, and the embedded dashboard JSON (`DATA`).

### 4.1 Uniqueness of Transaction-Level Quasi-Identifiers in Public Files

| Public Dataset | Total Rows | Quasi-Identifier Combination Tested | Unique Combinations | Uniqueness % | Indirect Risk Level |
| :--- | ---: | :--- | ---: | ---: | :---: |
| `clean_import_shipments.csv` | 17 | `(inv_date, qty_mt, inv_value_usd)` | 17 | **100.0%** | **HIGH** |
| `clean_import_payments.csv` | 36 | `(payment_date, payment_usd)` | 36 | **100.0%** | **HIGH** |
| `clean_purchases.csv` | 138 | `(inv_date, qty_mt, net_amount_aed)` | 137 | **99.3%** | **HIGH** |
| `clean_domestic_sales.csv` | 174 | `(inv_date, net_amount_aed)` | 171 | **98.3%** | **HIGH** |
| `clean_receivables_2025.csv` | 41 | `(inv_date, due_date, billed_gross_tranche_aed)` | 40 | **97.6%** | **HIGH** |
| `clean_payables_2025.csv` | 96 | `(inv_date, due_date, billed_net_of_cn_aed)` | 92 | **95.8%** | **HIGH** |
| `clean_exports.csv` | 271 | `(inv_date, net_amount_aed)` | 247 | **91.1%** | **MEDIUM–HIGH** |

### 4.2 Specific Commercial & Linkage Risks Identified
1. **Unique Large Shipment Fingerprints:** Bulk mill orders (e.g., `1,266.0 MT` HR Coil ordered `2026-06` for `AED 2.86M`) and mega-invoices (`AED 1.33M` on a single date) are **100% unique** — a trading partner, Chinese mill, freight forwarder, or Dubai competitor who knows one transaction date + weight could link `PARTY_006`, `PARTY_067`, or `PARTY_070` back to the real company and its trading relationships.
2. **Exact Margin & Unit Pricing Exposure:** Publishing exact back-to-back buy/sell prices (`matchedLots` in dashboard JSON + `eda_03_matched_back_to_back_physical_lots.csv`) reveals the company's realized trading spread (`+13.79%` on slitted HR Coil vs. `+1.42%` on HR Sheet) and exact AED/MT pricing.
3. **Working-Capital & Compliance Sensitivity:** Publicly stating exact overdue customer balances (`PARTY_008`: `AED 355.5k`), uninvoiced Delivery Note VAT cutoff (`AED 2.48M`), and supplier return rates (`PARTY_003`: `8.12%`) is commercially sensitive if the company can be indirectly linked.
4. **Broad Surface Area of Transaction-Level Data:** Transaction-level rows currently appear in `7` public locations: `data/processed/clean_*.csv`, `data/processed/cleaned_steel_analytics.xlsx`, `data/processed/sql_tables/*.csv`, `data/processed/steel_analytics.db`, `sql/02_seed_cleaned_data_mysql.sql`, `dashboard/powerbi_model/fact_*.csv`, and `dashboard/interactive_powerbi_preview.html`.

---

## 5. Publication Strategy Evaluation — Option A vs. Option B

| Criterion | Option A — Approved Actual-Value Publication *(Current State + History Scrub)* | Option B — Public-Safe Portfolio Version *(Scaled / Aggregated Public Edition)* |
| :--- | :--- | :--- |
| **Prerequisite** | **Explicit written/confirmed company authorization** covering public disclosure of exact AED/USD totals, dates, tonnages, unit spreads, and commercial insights | Use whenever authorization covers only anonymized portfolio showcase OR exact commercial disclosure is uncertain |
| **Financial Values** | Exact reconciled figures (`AED 19,767,273.19` Net Sales, `AED 24,812,447.55` Procurement, etc.) | Uniformly scaled by a confidential constant factor (e.g., `×k`) **OR** rounded/aggregated to monthly summaries (preserving **100%** of exact growth %, Pareto shares, concentration ratios, Gini/HHI, and analytical insights with transparent disclosure: *"Values uniformly scaled for commercial confidentiality"*) |
| **Transaction Drill-Downs** | Retained in dashboard & public CSVs (`PARTY_xxx`, `SAL_INV_xxx`) | Transaction-level drill-down tables removed from public dashboard; exact daily dates generalized to `YYYY-MM` (or date-shifted consistently); unique lot weights rounded |
| **Git History** | **MUST squash/rewrite history** to remove commits `7df66f2`, `2aa9feb`, `4596760` (`RAW_DOC_PREFIX`) | **MUST squash/rewrite history** to remove all earlier actual-value & pre-Option-A commits |
| **Analytical Credibility** | Highest numerical fidelity (exact 4-layer audit match to raw Excel) | Equally strong for recruiter/interview evaluation while demonstrating mature **enterprise data-governance judgment** |

---

## 6. Unresolved Risks & Publication Recommendation

### Unresolved Risks Blocking Unconditional Public Sign-Off
1. **CRITICAL — Git History Exposure (`7df66f2`, `2aa9feb`, `4596760`):** Pre-Option-A raw document/contract prefixes remain publicly reachable in older commits on GitHub.
2. **HIGH — Commercial Disclosure Scope Unconfirmed:** The project currently publishes exact real-world AED/USD amounts, exact dates, exact tonnages, and realized margins. We need your explicit confirmation whether the company's permission covers **Option A (exact actual values)** or whether we should produce **Option B (public-safe generalized/scaled edition)**.
3. **MEDIUM — Local macOS Paths (`59` occurrences in `9` docs):** Absolute `file:///Users/...` paths need conversion to relative GitHub links.

### Publication Status Recommendation
**`USER DECISION RECORDED: OPTION B (PUBLIC-SAFE PORTFOLIO VERSION)`**
- **Selected Strategy:** **Option B — Public-Safe Portfolio Version** (approved by project owner after Phase 1 review).
- **Scheduled Remediation (Before Final Public Push in Phases 6–8):**
  1. Preserve original raw workbook (`data/raw/`) and private mappings (`data/internal/`) strictly local & gitignored; complete Phases 2–3 technical verification on exact local cleaned datasets first.
  2. Produce the **Option B Public-Safe Portfolio Edition** for public GitHub publication (remove transaction-level drill-down tables, generalize dates/unique transaction fingerprints, apply transparent uniform scaling/aggregation where needed to eliminate indirect re-identification risk while preserving 100% of verified trends, ratios, and analytical insights).
  3. Convert all `59` remaining local `/Users/...` links in `9` docs to relative repository paths.
  4. Squash/rewrite Git history on a clean orphan branch at final publication (Phase 8) so commits `7df66f2`, `2aa9feb`, and `4596760` no longer expose pre-Option-A document prefixes.
