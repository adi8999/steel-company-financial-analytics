# Phase 6 — Resume, LinkedIn & Portfolio Case Study Summary

**Project:** End-to-End Steel Company Business & Financial Performance Analytics  
**Live 11-Page BI Dashboard:** https://adi8999.github.io/steel-company-financial-analytics/dashboard/interactive_powerbi_preview.html  
**GitHub Repository:** https://github.com/adi8999/steel-company-financial-analytics  
**Public Confidentiality Standard:** **Option B — Public-Safe Portfolio Edition** *(Direct identifiers removed, monetary/tonnage values uniformly scaled, daily dates generalized to `YYYY-MM`, transaction drill-downs omitted; all ratios, percentages, growth rates, concentration indices, and analytical conclusions match the verified source analysis).*

> [!NOTE]
> **Honesty Guardrail for Interviews & Resumes:** All business recommendations in this project are **analytical findings and proposed management actions** — never claim that the company has already implemented these recommendations or realized cash savings unless you personally verify post-project execution.

---

## 1. Resume Project Description (ATS-Ready)

**Steel Company Financial & Operational Performance Analytics** | *Python (Pandas, NumPy, Matplotlib, Seaborn), MySQL 8.0+, SQLite, Power BI (Star Schema, DAX), HTML/JS*  
*GitHub:* `github.com/adi8999/steel-company-financial-analytics` | *Live Dashboard:* `adi8999.github.io/steel-company-financial-analytics`

- **End-to-End Analytics Pipeline:** Transformed a 10-worksheet multi-currency B2B steel-trading Excel workbook (`19` months of sales, procurement, imports/exports, services, SG&A, and 2025 AR/AP) into an **18-table 3NF MySQL 8.0+ relational schema (`27` foreign keys, `1,595` rows)**, a **7-table Power BI Star Schema (`46` DAX measures)**, and an **11-page interactive BI dashboard**.
- **Forensic Data Cleaning & Accounting Controls:** Engineered a reproducible 23-rule Pandas pipeline that detected a **`2×` (`+100%`) Export subtotal double-count**, a **`+91%` supplier credit-note formula error**, and a **`3.48×` operating expense overstatement** caused by pass-through customs cargo valuations and vehicle CapEx — isolating true tracked OpEx at **`3.85%` of Net Sales**.
- **Analytical SQL & Working-Capital Analysis:** Authored **`22` analytical & validation SQL queries** (CTEs, `LAG()`, window functions, invoice-level 4-bucket AR/AP due-date aging), uncovering a **`50.8%` unposted `STATUS=1` AR backlog**, **`83.3%` late-payment frequency** on dated 2025 receipts, **`53.9%` Top-5 customer / `75.8%` Top-5 supplier concentration**, **`+13.79%` matched-lot spread on slitted HR Coil** (vs. `+1.42%` on plain HR Sheet), and a **`54.4%` bilateral contra-netting opportunity** across 8 dual-role trading partners.
- **Validation & Privacy Governance:** Built an automated **`28`-check cross-layer reconciliation suite** (`28/28 PASS`, `0.00` drift across Python, SQL, and Dashboard on core metrics and all `17` monthly revenue buckets) and published a confidentiality-safe **Option B** edition with direct identifiers removed, `YYYY-MM` date generalization, and uniform value scaling (`0` direct-identifier matches across `135` patterns).

---

## 2. LinkedIn Project Description (Ready to Post)

> **Built an End-to-End Data Analytics & BI Portfolio Project: Steel Company Financial & Operational Performance Analytics**
>
> Real-world business spreadsheets are messy — and analyzing them safely requires equal parts technical skill, accounting discipline, and data privacy governance.
>
> Working with 19 months of multi-currency UAE steel-trading operations (published as a **confidentiality-safe Option B edition** with direct identifiers removed, month-level dates, and uniformly scaled figures), I built a full analytics stack using **Python (Pandas, Matplotlib, Seaborn)**, **MySQL 8.0+ / SQLite**, and an **11-page interactive Power BI-style dashboard**.
>
> **Key analytical discoveries:**
> - **Caught Major Spreadsheet Errors Before Modeling:** Fixed a `2×` Export subtotal double-count, a `+91%` credit-note formula bug, and separated pass-through customs cargo valuations + vehicle CapEx out of OpEx (`3.48×` cost overstatement prevented; verified OpEx = **`3.85%` of Net Sales**).
> - **Separated Physical Inventory from Open Purchase Orders:** Kept received imported stock (`IN STOCK JAN-26` snapshot) strictly separate from unreceived open mill purchase orders (`OPEN_ORDER`) and refused to present `Sales − Purchases` as Net Profit where closing yard stock and full overhead accounts are unavailable.
> - **Uncovered Actionable Management Opportunities:** Identified **`53.9%` Top-5 customer / `75.8%` Top-5 supplier concentration**, a **`50.8%` unposted 2025 AR clerical backlog**, **`+13.79%` matched-lot spread on slitted HR Coil** (nearly `10×` plain HR Sheet's `+1.42%`), and a **`54.4%` bilateral contra-netting opportunity** across 8 dual-role trading partners.
> - **Verified Every Number End-to-End:** Passed **`28 / 28` automated cross-layer reconciliation checks** across cleaned Python datasets, the 18-table SQL database, and the live interactive dashboard.
>
> Explore the live 11-page interactive dashboard and GitHub repository:
> - Live Dashboard: https://adi8999.github.io/steel-company-financial-analytics/
> - GitHub Repo: https://github.com/adi8999/steel-company-financial-analytics
>
> `#DataAnalytics` `#SQL` `#MySQL` `#Python` `#PowerBI` `#BusinessIntelligence` `#FinancialAnalytics` `#DataGovernance` `#PortfolioProject`

---

## 3. Portfolio Case Study Summary (2-Minute Recruiter Read)

### Context & Challenge
Manual multi-tab Excel reporting left a B2B steel trading company with overstated export sales, inflated operating expenses, fragmented counterparty names, and unclear separation between received stock and open overseas mill purchase orders.

### Technical Solution
1. **Audit & Cleaning (Python/Pandas):** Documented `23` cleaning rules fixing subtotal double-counts, rescuing cheque values embedded in text remarks, reclassifying pass-through customs cargo values and vehicle CapEx, and consolidating `18` counterparty spelling variants.
2. **Relational Modeling & SQL (MySQL 8.0+ / SQLite Mirror):** Normalized 10 flat tabs into `18` 3NF `InnoDB` tables (`27` foreign keys, `1,595` rows) to prevent header-vs-line join fan-out, supported by `22` analytical and validation queries (`[Q01]`–`[Q16]`, `[V01]`–`[V04]`).
3. **Interactive BI & Governance (Power BI Star Schema + 11-Page Web App):** Built a 7-table Star Schema (`46` DAX measures) and an 11-page interactive dashboard covering Executive Overview, Sales, Procurement, Expenses, Import/Export, Payments, Inventory vs. Open Orders, Invoice-Level AR/AP Aging, Counterparty Concentration, Recorded Cash Movements, and 5-part Business Insights.
4. **Validation & Privacy-by-Design:** Verified `28 / 28` cross-layer reconciliation checks and shipped a **Public-Safe Option B Edition** (uniformly scaled values, `YYYY-MM` dates, no transaction drill-downs, `0` direct-identifier matches across `135` patterns) so recruiters can explore real-world analytics rigor without compromising commercial confidentiality.

### Analytical Takeaways (Proposed Management Actions)
- **Prioritize Value-Added Processing:** Focus capital toward slitted HR Coil (`+13.79%` matched spread) over thin commodity sheet resales (`+1.42%`).
- **Close Working-Capital & Billing Gaps:** Clear the `50.8%` `STATUS=1` AR posting backlog, convert pending Aug–Sep Delivery Notes into formal Tax Invoices, and extend AR/AP tracking into 2026.
- **Reduce Counterparty & Inventory Risk:** Evaluate monthly bilateral contra-netting (`54.4%` float-reduction potential across `8` dual-role partners), conduct a physical yard count to refresh the static Jan-26 stock tag, and diversify Tier-A buyer/mill reliance.
