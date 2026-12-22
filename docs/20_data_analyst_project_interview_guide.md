# Phase 7 — Data Analyst Project Interview Preparation Guide

> **Project:** End-to-End Steel Company Business & Financial Performance Analytics  
> **Live Public Portfolio Dashboard (Option B):** https://adi8999.github.io/steel-company-financial-analytics/  
> **GitHub Repository:** https://github.com/adi8999/steel-company-financial-analytics  
> **Confidentiality Note:** All monetary figures below reference the **Option B Public-Safe Portfolio Edition** (uniformly scaled generalized values) alongside exact, scale-invariant ratios, percentages, and technical architecture counts.

---

## Section A — Natural Project Introduction (Spoken Interview Pitch)

### 60–90 Second Version (Recommended for "Tell me about your best project")

> "My most recent end-to-end project is a Business and Financial Performance Analytics solution built from a real 11-sheet operational workbook of a UAE steel trading company. The workbook had typical real-world data problems: embedded Excel subtotal rows that double-counted export sales and purchase returns, an exact duplicate delivery note, 18 inconsistent customer and supplier spelling variants, pass-through cargo values mixed into operating expenses, and missing tax or balance cells.
>
> I preserved the original Excel file read-only and built a reproducible Python and Pandas cleaning pipeline that standardized dates, unified all counterparties into 97 anonymized entities, separated UAE 5% Output VAT from 0% zero-rated Saudi export sales, and logged every transformation in an audit trail.
>
> Next, I designed an 18-table Third Normal Form MySQL schema with 27 foreign keys and 1,595 normalized rows so multi-line invoices never fan out when joined to credit notes or payment ledgers, and I wrote 22 analytical SQL queries using CTEs, window functions, and invoice-level AR/AP due-date aging. I validated the schema and all 22 queries on a local SQLite mirror while documenting native MySQL server execution honestly as a local-credential step.
>
> Finally, I built a 7-table Power BI Star Schema with 49 DAX measures and published an 11-page interactive BI dashboard on GitHub Pages covering Executive Overview, Sales With vs. Without Tax, Procurement, Expenses, Imports & Exports, Inventory vs. Open Purchase Orders, Receivables & Payables Aging, Concentration Risk, Recorded Cash Movements, and Actionable Business Insights—reconciling 28 out of 28 automated checks across Excel, Python, SQL, and the dashboard. To protect company confidentiality on GitHub, I published an Option B generalized scaled edition publicly while maintaining a separate private local dashboard for exact internal figures."

### 30-Second Elevator Version (Quick Recruiter Screen)

> "I built an end-to-end financial analytics project from an 11-sheet UAE steel trading workbook using Python, MySQL, and Power BI. I cleaned real-world accounting anomalies like double-counted subtotals, duplicate invoices, and misclassified pass-through expenses; normalized the data into an 18-table 3NF schema with 22 SQL queries and a 7-table Star Schema with 49 DAX measures; and published an 11-page interactive BI dashboard backed by 28 automated 4-layer reconciliation checks and strict privacy anonymization."

---

## Section B — Technical Interview Questions & Beginner-Friendly Answers

### 1. Excel Data Cleaning
**Q: What messy data issues did you find in the raw Excel workbook, and how did you handle them?**  
**A:** Before writing code, I inspected every sheet cell by cell and found real bookkeeping issues:
- **Subtotal double-counting:** The raw `Export` grand total (`K346`) summed monthly subtotal rows together with line items, doubling displayed exports, and `CN PARTY!M22` did the same for purchase returns. I dropped embedded subtotal rows cleanly in Python and computed all totals from verified line items.
- **Exact duplicate vs. reused key:** `SALSE` Row 196 was an exact cell-for-cell duplicate of Row 194, so I removed it and logged it. Row 195 reused a delivery note number (`DN/0120`) on a different date and amount, so I preserved it with an explicit `is_suspected_duplicate_key` audit flag rather than silently deleting valid revenue.
- **Blank formula cell & date/weight typos:** `SALSE!M80` contained a space (`' '`) instead of `Net + VAT`, 53 October 2025 export dates had trailing tab characters (`\t`), and a few rows had decimal/copy-down weight typos. Every fix was non-destructive (raw workbook untouched) and recorded in `cleaning_audit_log.csv`.

### 2. Python and Pandas
**Q: Why did you use Python (Pandas) instead of doing all cleaning inside Excel?**  
**A:** Excel manual edits are hard to repeat, easy to break, and leave no audit trail. With Python and Pandas (`scripts/03_clean_and_prepare_data.py`), every cleaning rule—parsing dates, mapping 18 spelling variants to 97 canonical `PARTY_xxx` IDs, splitting clearing bills into ~1.72% commission OpEx vs. pass-through cargo principal, and running automated assertions—is 100% repeatable in seconds whenever a new month of data arrives.

### 3. Missing Values
**Q: How did you handle missing values in the dataset?**  
**A:** I never invented or guessed missing numbers. Where missing values had an exact deterministic formula—like blank `TOTAL AMOUNT` in `SALSE!M80` where both `NET AMOUNT` and `VAT 5%` existed, or blank December 2025 AP balance cells—I computed them transparently and logged the rule. Where data was genuinely absent in the source—such as item descriptions and weights on Feb–Sep 2026 summary invoices, or missing rent/depreciation/2026 cash collections—I kept them as `NULL` / `Unspecified (Invoice Summary)` and disclosed the exact limitation on the dashboard.

### 4. Duplicate Records
**Q: How do you decide whether a duplicate record should be deleted or kept?**  
**A:** I verify duplicates at the business-grain level instead of blindly running `drop_duplicates()`:
- If every field (date, customer, document number, item, amount) is identical—like `SALSE` Row 196—it is a genuine copy-paste duplicate and gets removed with an audit log entry.
- If two rows share an invoice or delivery-note number with different amounts or dates—like `DN/0120`—deleting it could erase real sales, so I retain it with an audit flag for finance review.
- On the Export sheet, identical truck loads on the same invoice represented legitimate multi-truck dispatches, so I verified them against totals and preserved them.

### 5. SQL Joins
**Q: What join problem happens with multi-line invoices, and how did you prevent it?**  
**A:** If you join a multi-line `sales_lines` table directly to a multi-tranche `receivables` or `credit_notes` table on `invoice_no`, SQL creates a **many-to-many fan-out** (Cartesian multiplication) that inflates revenue and payments. I prevented this by separating invoice **headers** (`domestic_sales_documents`, `purchase_invoices`, `export_invoices`) from **line items** (`domestic_sales_lines`, `purchase_lines`, `export_lines`) in 3NF and always joining payments or credit notes at the header grain.

### 6. `GROUP BY` and `HAVING`
**Q: Explain the difference between `WHERE` and `HAVING` using an example from your project.**  
**A:** `WHERE` filters individual rows **before** aggregation; `HAVING` filters grouped summaries **after** `GROUP BY`. In my 2025 Accounts Receivable aging query (`Q14`), I grouped payment tranches by `customer_party_id` and used `HAVING ROUND(SUM(billed_gross_tranche_aed - received_posted_aed), 2) > 0.50` to exclude `PARTY_014`, whose individual invoices had offsetting over/under-postings that netted to `AED 0.00` at the customer account level.

### 7. Window Functions
**Q: Which SQL window functions did you use and why?**  
**A:** I used:
- **`LAG()`** to compare each month's revenue, purchases, and expenses against the prior month for safe Month-over-Month (MoM) growth %.
- **`SUM() OVER (ORDER BY ...)`** to compute Year-to-Date (YTD) running revenue totals and cumulative Pareto shares for customer and supplier concentration.
- **`RANK()` / `DENSE_RANK()`** to rank top customers, suppliers, and product categories cleanly without losing tied rows.

### 8. Database Normalization
**Q: Why did you normalize 11 Excel sheets into 18 relational tables?**  
**A:** Raw Excel tabs mix multiple entities in one grid—for example, the `Import` tab stored contracts, multiple shipments per contract, and 36 USD wire instalments inside one sheet. Normalizing into 18 Third Normal Form (3NF) tables (`dim_counterparties`, 6 header tables, 4 line tables, and 7 sub-ledger/event tables) eliminates update anomalies, prevents duplicate-key fan-out, and guarantees `AED 0.00` header-to-line financial drift.

### 9. Primary and Foreign Keys
**Q: How did you design primary and foreign keys without inventing fake relationships?**  
**A:** I verified key uniqueness and 100% referential coverage in Python before adding any constraint. That gave **18 Primary Keys** and **27 Foreign Keys** with **0 orphan records**. Where a link was genuinely incomplete or unsupported in the source data (such as unnumbered service bills or unlinked ad-hoc expenses), I did not fabricate artificial foreign keys.

### 10. MySQL vs. SQLite
**Q: What is the difference between MySQL and SQLite, and how did you handle both in this project?**  
**A:** MySQL is a full client-server RDBMS suited for multi-user production systems with strict `DECIMAL(14,2)` fixed-point arithmetic, `InnoDB` foreign keys, and functions like `DATE_FORMAT()` and `DATEDIFF()`. SQLite is a lightweight serverless file database (`steel_analytics.db`) ideal for portable local testing and CI reproducibility. In this project, I authored native MySQL 8.0+ DDL and 22 analytical/validation queries (`sql/01`–`04`) and verified all 18 tables, 27 InnoDB foreign keys, 1,595 rows, and all **22 queries natively on live MySQL Community Server 26.10.0** (using a dedicated least-privilege local user `steel_analyst@localhost` and encrypted `mysql_config_editor` login-path) with **0 numeric variances** against the SQLite mirror. During parity testing, I also caught and fixed a non-deterministic `ORDER BY` tie-breaker in `Q10` so both engines return identical row ordering.

### 11. Power BI Dashboards & Star Schema
**Q: Why did you build a separate 7-table Star Schema for Power BI instead of loading all 18 3NF tables directly?**  
**A:** 3NF schemas are great for data integrity, but too many normalized joins slow down BI models and create ambiguous filter paths. For Power BI's VertiPaq engine, I transformed the 18 tables into a clean **7-table Star Schema** (3 dimensions: `dim_calendar`, `dim_counterparty`, `dim_product_category`; 4 unified fact tables: `fact_sales_unified`, `fact_procurement_unified`, `fact_expenses_unified`, `fact_payments_and_balances`) with clean `1:*` single-direction relationships so one set of global slicers filters all 11 pages consistently.

### 12. DAX Measures
**Q: Walk me through a few DAX measures you built in `dashboard/dax_measures.dax`.**  
**A:** I authored **49 explicit DAX measures** covering revenue, procurement, OpEx, inventory, aging, and growth:
- **Tax-aware sales:** Separate measures for `Net Sales (Excl. VAT)`, `5% UAE Output VAT`, and `Gross Sales (Incl. VAT)`, plus effective blended VAT % using safe `DIVIDE()`.
- **Safe time-intelligence:** `MoM Growth %` excludes the partial 15-day `2026-09` month from full-month comparisons, and `Matched-Window YoY Growth %` compares equivalent `May–Aug 2026` vs. `May–Aug 2025` periods (`+670.8%`) so partial-year totals never distort YoY percentages.
- **Separated Inventory vs. Open POs:** Separate `CALCULATE()` filters for `stock_disposition = "IN STOCK JAN-26"` vs. `"OPEN_ORDER"` so unreceived purchase orders never inflate physical inventory.

### 13. KPI Validation
**Q: How did you verify that your dashboard KPIs were accurate?**  
**A:** I built an automated 4-layer reconciliation script (`scripts/10_cross_layer_kpi_reconciliation.py`) that independently computes 28 KPIs across **Layer 1 (Raw Excel)**, **Layer 2 (Cleaned Python CSVs)**, **Layer 3 (SQL Database)**, and **Layer 4 (Dashboard JSON payload)**, asserting `<= AED 0.05` tolerance across Layers 2–4 and explaining every deliberate raw-Excel cleaning adjustment. All **28/28** checks pass on the public Option B edition (and **34/34** checks pass on the private local exact edition).

---

## Section C — Business Interview Questions & Answers

### 1. Customer Concentration
**Q: What did you discover about customer dependency, and why does it matter?**  
**A:** The top 5 customers generate **53.88%** of total net sales, with the #1 customer (`PARTY_006`) alone contributing **16.67%**. High concentration creates revenue and cash-flow vulnerability if even one key buyer pauses orders or delays payment—especially since several top buyers are also domestic suppliers (dual-role traders). Management should track top-account order frequency monthly and diversify mid-tier UAE/GCC buyers.

### 2. Supplier Concentration
**Q: What risks did you find on the supplier side?**  
**A:** The top 5 suppliers represent **75.84%** of total steel procurement, led by a single Chinese mill (`PARTY_067` at **21.71%**), with overseas imports heavily concentrated in China. Any mill delay, freight spike, or credit tightening could disrupt stock availability. Management should qualify backup regional/Indian mills and benchmark domestic vs. import landed costs.

### 3. Procurement
**Q: How does the company source steel, and what should management watch?**  
**A:** Procurement splits between **UAE domestic stockists** (billed in AED with 5% Input VAT, fast turnaround for back-to-back trades) and **overseas direct mill imports** (billed in USD CIF, converted at the fixed `3.6725` AED peg, requiring multi-month advance wires). Mixing both without tracking currency and lead times can trap working capital in long-cycle imports.

### 4. Sales & UAE VAT Treatment
**Q: Why did you build a "Without Tax vs. With Tax" toggle on Page 2?**  
**A:** In the UAE, domestic tax invoices and uninvoiced delivery notes carry **5% Output VAT**, whereas **KSA overland exports are 0% zero-rated**. Management evaluates revenue performance on **Net Sales (Without Tax: AED 19.77M scaled)** because VAT belongs to the Federal Tax Authority, whereas credit/collections teams collect **Gross Sales (With Tax: AED 20.47M scaled; AED 698.8k Output VAT)**. Showing both side-by-side eliminates confusion between sales reporting and cash receivables.

### 5. Inventory & Open Purchase Orders
**Q: Why did you separate Physical Inventory from Open Purchase Orders?**  
**A:** Combining them into one number creates a false impression of sellable stock. In this dataset, **Physical Inventory (`IN STOCK JAN-26`: AED 5.82M / 2,603.7 MT across 9 lots)** is a static January 2026 arrival snapshot (post-Jan local drawdowns are unrecorded), whereas **Open Purchase Orders (`OPEN_ORDER`: AED 4.05M / 1,790.1 MT across 2 Jun-2026 mill contracts)** represent unreceived future commitments. Keeping them strictly separate gives management an honest view of working-capital exposure vs. available yard stock.

### 6. Receivables, Payables & Bilateral Netting
**Q: What stood out in Receivables and Payables?**  
**A:** On the available 2025 domestic AR/AP sub-ledgers, invoice-level aging shows **AED 1.59M** in unposted 2025 receivables (including a large `STATUS=1` posting backlog where cheques/status were flagged paid without posting cash amounts) alongside **AED 3.11M** in combined payables (`AED 970.1k` 2025 local AP + `AED 2.14M` open overseas mill commitments). Even better, I discovered **10 dual-role traders** who both buy from and sell to the company—creating a **54.36% bilateral contra-netting opportunity** (`AED 9.11M` scaled) to reduce redundant cheque/cash turnover.

### 7. Cash Movement vs. Cash Flow Statement
**Q: Why did you label Page 10 "Recorded Cash Movement" instead of "Cash Flow Statement"?**  
**A:** A true accounting Cash Flow Statement requires opening bank balances, all customer collections, all supplier payouts, financing flows, and full overheads. Because the workbook omits 2026 customer cash receipts and 2026 local supplier AP payments, summing only recorded payment tabs produces a large negative figure (`-AED 12.61M` scaled) that reflects **missing collection tabs**, not an actual bank cash crash. Calling it "Recorded Cash Movement" with an explicit accounting boundary prevents misleading executives.

### 8. Financial Limitations
**Q: What financial metrics can this dataset NOT calculate?**  
**A:** It cannot calculate **company-wide Gross Profit or Net Profit** (missing opening/closing yard inventory counts, lot-level COGS across summary invoices, rent, depreciation, and bank/FX fees), **live Sep-2026 physical inventory**, **2026 AR/AP aging**, or a **complete Cash Flow Statement**. Instead of fabricating estimates, I documented every missing field in an "Unavailable KPIs Matrix" on Page 11 and provided honest partial proxies like the **+7.40% matched-lot physical trading spread** across 32 verified back-to-back lots.

### 9. Management Recommendations
**Q: If you presented to the Managing Director tomorrow, what top 3 actions would you recommend?**  
**A:**
1. **Close bookkeeping gaps immediately:** Clear the 2025 `STATUS=1` AR posting backlog, convert Aug–Sep 2026 uninvoiced delivery notes into formal UAE tax invoices, and enforce itemized SKU/tonnage entry on 2026 local sales.
2. **Conduct a physical yard stock audit & track open mill orders separately:** Verify how much of the Jan-26 imported stock snapshot remains unsold and align new mill commitments with real demand.
3. **Reduce concentration & cash friction:** Formalize bilateral contra-netting agreements with dual-role UAE traders, investigate why KSA overland exports stopped after Jan 2026, and diversify top-5 supplier/customer exposure.

---

## Section D — 10 Challenging Interview Questions & Honest Answers

### 1. Why did you choose this project?
> "Many portfolio projects use clean, synthetic Kaggle CSVs that don't reflect how messy real company spreadsheets are. I had permission to work with a real 11-sheet steel trading workbook from a UAE company, which let me solve genuine accounting, data-modeling, UAE VAT, AR/AP aging, and confidentiality challenges—the exact work a Data Analyst does on the job."

### 2. What was the biggest challenge?
> "Reconciling domain accounting logic rather than just writing code. For example, 5 customs clearing invoices in the `Services` tab looked like `AED 2M+` in operating expenses until I cross-checked them against the `PURCHASE` and `PAYMENT PAYBLE` tabs and proved that ~98.3% was pass-through cargo principal and only ~1.72% was true clearing commission. Catching that prevented a massive OpEx overstatement."

### 3. How did you identify incorrect data?
> "I combined programmatic profiling with domain cross-checks: comparing Excel formula strings (`data_only=False`) against cached values (`data_only=True`) to expose subtotal double-counts in `Export!K346` and `CN PARTY!M22`, running unit-economics sanity checks (`Net / Qty MT`) to catch a `90.04` vs `9.04 MT` decimal typo, and testing `Net + 5% VAT = Gross` on every row to catch the blank `' '` cell in `SALSE!M80`."

### 4. How did you verify your results?
> "I built an automated 4-layer reconciliation script (`scripts/10_cross_layer_kpi_reconciliation.py`) that recomputes key KPIs independently from Raw Excel, Cleaned Python CSVs, the SQL database, and the embedded Dashboard JSON, verifying zero material drift across 28 checks on the public Option B edition and 34 checks on the private exact local edition."

### 5. Why did you normalize the database?
> "Because multi-line invoices, partial credit notes, and multi-tranche cheque payments exist at different grains. Normalizing into 18 3NF tables with strict Header-Line separation ensures every entity is stored once, foreign keys enforce referential integrity (`0` orphans), and `SUM()` aggregations never double-count when joining across tables."

### 6. What is the difference between sales and profit?
> "Sales (revenue) is the net value billed to customers before VAT (`Net Sales`). Profit requires subtracting the exact **Cost of Goods Sold (COGS)** for only the items actually sold (adjusted for opening and closing inventory) to get **Gross Profit**, and then subtracting all operating expenses, rent, depreciation, finance/FX charges, and taxes to get **Net Profit**. In trading companies that buy bulk mill shipments held in inventory, `Sales - Purchases` is completely wrong and is never profit."

### 7. Why is physical inventory different from open purchase orders?
> "Physical inventory is steel that has actually arrived and is sitting in the yard—it can be sold or inspected today and ties up working capital immediately. Open purchase orders are unreceived mill contracts still in production or transit; they represent future supply commitments and payment obligations, not sellable stock on hand."

### 8. What would you do if the company provided new data?
> "Because the entire pipeline is scripted and parameterized, I would drop the updated Excel workbook into gitignored `data/raw/`, run the data inspection and cleaning script (`03_clean_and_prepare_data.py`), inspect the audit log for any new spelling variants or anomalies, refresh the SQL tables, Star Schema, and dashboards, and re-run the automated 4-layer reconciliation and privacy audit before releasing anything."

### 9. What would you improve in the project?
> "Three concrete next steps: first, ingest the missing accounting ledgers (2026 customer collections, 2026 local AP, perpetual yard inventory movements, and full overhead accounts) so true COGS, Gross/Net Profit, and a complete Cash Flow Statement become possible; second, automate scheduled MySQL ETL refreshes as monthly ERP exports arrive; and third, publish a live `.pbix` Power BI Service workspace with row-level security and scheduled refresh."

### 10. What would you do if your SQL and dashboard figures did not match?
> "I would never hardcode numbers to force them to match. I would isolate the mismatch step by step: first check active dashboard filters/date ranges and partial-month exclusions; second check row counts and `NULL`/sign conventions (for example, credit notes stored as positive in SQL vs. negative in a unified Star Schema fact table); third check join cardinality for many-to-many fan-out; and fourth trace one mismatched month or invoice back to the exact source row in Python and raw Excel until the root cause is fixed."
