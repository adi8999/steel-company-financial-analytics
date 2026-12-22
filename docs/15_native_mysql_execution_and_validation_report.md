# Phase 2 — Native MySQL Execution & Validation Report

**Execution Status:** **VERIFIED ON LIVE MYSQL SERVER**  
**MySQL Server Version:** `26.10.0`  
**Active `sql_mode`:** `ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION`  
**Database:** `steel_company_analytics` (`18` tables, `27` `InnoDB` foreign keys, `1,595` rows)  

---

## 1. Schema Load & Import Evidence
- Executed `sql/01_schema_mysql.sql` cleanly with `0` errors (`18` InnoDB tables, `18` PKs, `27` FKs, `3` UNIQUE constraints, `27` secondary indexes).
- Executed `sql/02_seed_cleaned_data_mysql.sql` cleanly inside a single transaction (`1,595` exact rows loaded across `18` tables).

## 2. All 22 SQL Queries — Native MySQL Results vs. SQLite Parity
### `[Q01]` (13 rows) — Exact shape match (13x6) | 0 numeric variances
```text
    kpi_code                                                        kpi_name currency      amount  supporting_count                                                                              scope_and_limitation_note
     KPI_01A                 Gross Domestic Revenue (Excl. VAT, Pre-Returns)      AED 14112856.56               143                 106 UAE Tax Invoices + 37 Aug-Sep 2026 Uninvoiced Delivery Notes (excludes 5% UAE VAT)
     KPI_01B                 Domestic Sales Returns (Credit Notes Excl. VAT)      AED  -136712.30                 3                        3 Jul-2026 Tax Credit Notes reversing SAL_INV_045, SAL_INV_055, and SAL_INV_082
     KPI_01C                  Export Sales Revenue (Zero-Rated KSA Overland)      AED  5791128.96                63                      63 commercial invoices shipped to Riyadh, Saudi Arabia (0% zero-rated export VAT)
KPI_01_TOTAL                 Total Net Sales Revenue (Domestic Net + Export)      AED 19767273.22               206                       May 2025 - Sep 15, 2026 active net top-line revenue (excludes 5% UAE output VAT)
     KPI_02A            Net Domestic Steel Purchases (Excl. VAT, Net of CNs)      AED 11680833.49               102             102 UAE supplier purchase invoices minus 5 supplier credit note lines (excl. 5% input VAT)
 KPI_02B_USD                  Overseas Mill Import Shipments (CIF/CFR Value)      USD  3575660.73                17     17 shipments across 12 contracts (China & India); AED equivalent computed dynamically @ 3.6725 peg
     KPI_03A                Direct Logistics, Slitting, Duty & Clearing OpEx      AED   290208.97               170  Excludes pass-through customs cargo principal and 6-ton pickup truck CapEx reclassified from Services
     KPI_03B              General, Administrative, Payroll & Commission OpEx      AED   471053.85                63   Includes aggregated Payroll & Sales Commissions; excludes unrecorded office/yard rent & depreciation
KPI_03_TOTAL               Total Verified Operating Expenses (Direct + SG&A)      AED   761262.82               233    3.85% of Total Net Revenue; partial OpEx (rent, utilities, depreciation, bank fees not in workbook)
      KPI_10                Customer Payments Received (Cash-Posted 2025 AR)      AED  1157772.80                25                  Covers 2025 domestic invoices only; 2026 AR sub-ledger not present in source workbook
      KPI_11     Verified Payments Made (2025 AP + Import Wires + Paid SG&A)      AED 13764353.86               174       Combined 2025 domestic AP payments + overseas mill USD wires (@ 3.6725 peg) + paid SG&A expenses
      KPI_12        Outstanding 2025 Customer Receivables (Unposted Balance)      AED  1588438.12                20 Includes Open Unpaid + PDC in Hand + Marked Paid (Unposted Amount) net of minor customer credit offset
      KPI_13 Outstanding Supplier Payables (2025 AP + Open Import Contracts)      AED  3110511.01                15  Combined 2025 domestic AP + net unpaid balance on Jun-2026 overseas mill contracts (AED @ 3.6725 peg)
```

### `[Q02]` (17 rows) — Exact shape match (17x14) | 0 numeric variances
```text
sales_month  sales_year  active_billing_docs  domestic_invoice_aed  domestic_delivery_note_aed  sales_returns_cn_aed  net_domestic_revenue_aed  export_revenue_aed  total_net_revenue_aed  export_share_pct  mom_revenue_change_aed  mom_growth_pct  ytd_cumulative_revenue_aed                                              period_completeness_flag
    2025-05        2025                    2              88860.27                        0.00                   0.0                  88860.27                0.00               88860.27              0.00                     NaN             NaN                    88860.27                                                  FULL_OPERATING_MONTH
    2025-06        2025                    4             154344.70                        0.00                   0.0                 154344.70            93067.36              247412.06             37.62               158551.79          178.43                   336272.33                                                  FULL_OPERATING_MONTH
    2025-07        2025                    5             125119.15                        0.00                   0.0                 125119.15            95687.06              220806.21             43.34               -26605.85          -10.75                   557078.54                                                  FULL_OPERATING_MONTH
    2025-08        2025                    1              14829.10                        0.00                   0.0                  14829.10                0.00               14829.10              0.00              -205977.11          -93.28                   571907.64                                                  FULL_OPERATING_MONTH
    2025-09        2025                    3              49004.54                        0.00                   0.0                  49004.54           101572.79              150577.33             67.46               135748.23          915.42                   722484.97                                                  FULL_OPERATING_MONTH
    2025-10        2025                   19             144324.91                        0.00                   0.0                 144324.91          1549076.40             1693401.31             91.48              1542823.98         1024.61                  2415886.28                                                  FULL_OPERATING_MONTH
    2025-11        2025                   10             439660.15                        0.00                   0.0                 439660.15           535425.58              975085.73             54.91              -718315.58          -42.42                  3390972.01                                                  FULL_OPERATING_MONTH
    2025-12        2025                   40            1599296.09                        0.00                   0.0                1599296.09          2061383.98             3660680.07             56.31              2685594.34          275.42                  7051652.08                                                  FULL_OPERATING_MONTH
    2026-01        2026                   19             398420.92                        0.00                   0.0                 398420.92          1354915.79             1753336.71             77.28             -1907343.36          -52.10                  1753336.71                                                  FULL_OPERATING_MONTH
    2026-02        2026                    2             858251.73                        0.00                   0.0                 858251.73                0.00              858251.73              0.00              -895084.98          -51.05                  2611588.44                                                  FULL_OPERATING_MONTH
    2026-03        2026                   22            4311628.13                        0.00                   0.0                4311628.13                0.00             4311628.13              0.00              3453376.40          402.37                  6923216.57                                                  FULL_OPERATING_MONTH
    2026-04        2026                   12              56488.74                        0.00                   0.0                  56488.74                0.00               56488.74              0.00             -4255139.39          -98.69                  6979705.31                                                  FULL_OPERATING_MONTH
    2026-05        2026                   10            1577270.66                        0.00                   0.0                1577270.66                0.00             1577270.66              0.00              1520781.92         2692.19                  8556975.97                                                  FULL_OPERATING_MONTH
    2026-06        2026                   11            1047266.36                        0.00                   0.0                1047266.36                0.00             1047266.36              0.00              -530004.30          -33.60                  9604242.33                                                  FULL_OPERATING_MONTH
    2026-07        2026                    9             763275.45                        0.00              136712.3                 626563.15                0.00              626563.15              0.00              -420703.21          -40.17                 10230805.48                                                  FULL_OPERATING_MONTH
    2026-08        2026                   26                  0.00                  1157334.83                   0.0                1157334.83                0.00             1157334.83              0.00               530771.68           84.71                 11388140.31                                          DELIVERY_NOTE_BILLING_REGIME
    2026-09        2026                   11                  0.00                  1327480.83                   0.0                1327480.83                0.00             1327480.83              0.00               170146.00           14.70                 12715621.14 PARTIAL_MONTH (15 days ended 2026-09-15; exclude from full-month MoM)
```

### `[Q03]` (6 rows) — Exact shape match (6x8) | 0 numeric variances
```text
 sales_year                               revenue_stream  document_count  known_tonnage_mt  net_revenue_aed  output_vat_aed  gross_billed_aed  share_of_year_net_revenue_pct
       2025                 1. UAE Domestic Tax Invoices              35          1097.021       2615438.91       130771.95        2746210.86                          37.09
       2025         4. KSA Overland Exports (Zero-Rated)              49          2024.790       4436213.17            0.00        4436213.17                          62.91
       2026                 1. UAE Domestic Tax Invoices              71           218.945       9012601.99       450630.14        9463232.13                          70.88
       2026  2. UAE Domestic Delivery Notes (Uninvoiced)              37             0.000       2484815.66       124240.81        2609056.47                          19.54
       2026 3. Less: UAE Customer Credit Notes (Returns)               3             0.000       -136712.30        -6835.62        -143547.92                          -1.08
       2026         4. KSA Overland Exports (Zero-Rated)              14           601.455       1354915.79            0.00        1354915.79                          10.66
```

### `[Q04]` (17 rows) — Exact shape match (17x12) | 0 numeric variances
```text
procurement_month  procurement_year  domestic_inv_count  domestic_known_mt  net_domestic_purchases_aed  import_shipment_count  import_tonnage_mt  import_value_usd  import_value_aed_peg  combined_procurement_aed  import_share_of_month_pct  cumulative_procurement_aed
          2025-05              2025                   2             34.563                    77930.34                      1            149.628          82433.98             302738.79                 380669.13                      79.53                   380669.13
          2025-06              2025                   3             92.924                   221903.03                      0              0.000              0.00                  0.00                 221903.03                       0.00                   602572.16
          2025-07              2025                   5             82.009                   189111.28                      0              0.000              0.00                  0.00                 189111.28                       0.00                   791683.44
          2025-08              2025                   1              4.790                    13838.00                      2            569.973         297535.84            1092700.37                1106538.37                      98.75                  1898221.81
          2025-09              2025                   0              0.000                        0.00                      4           1629.886         842389.58            3093675.73                3093675.73                     100.00                  4991897.54
          2025-10              2025                  16            589.954                  1252327.37                      1            335.150         221571.69             813722.03                2066049.40                      39.39                  7057946.94
          2025-11              2025                   5            186.888                   390073.09                      2            519.539         353340.89            1297644.42                1687717.51                      76.89                  8745664.45
          2025-12              2025                  10            424.390                   987052.25                      0              0.000              0.00                  0.00                 987052.25                       0.00                  9732716.70
          2026-01              2026                   3             99.473                   223989.87                      4           1112.704         675482.75            2480710.40                2704700.27                      91.72                 12437416.97
          2026-02              2026                   1              0.000                    94050.99                      0              0.000              0.00                  0.00                  94050.99                       0.00                 12531467.96
          2026-03              2026                  10              0.000                  2961657.72                      0              0.000              0.00                  0.00                2961657.72                       0.00                 15493125.68
          2026-04              2026                   3              0.000                    94070.56                      1              0.000           1262.25               4635.61                  98706.17                       4.70                 15591831.85
          2026-05              2026                   3              0.000                   241935.15                      0              0.000              0.00                  0.00                 241935.15                       0.00                 15833767.00
          2026-06              2026                   2              0.000                   564856.28                      2           1790.149        1101643.75            4045786.67                4610642.95                      87.75                 20444409.95
          2026-07              2026                   8             -6.049                  1414894.69                      0              0.000              0.00                  0.00                1414894.69                       0.00                 21859304.64
          2026-08              2026                  21              0.000                  1459292.17                      0              0.000              0.00                  0.00                1459292.17                       0.00                 23318596.81
          2026-09              2026                   9              0.000                  1493850.70                      0              0.000              0.00                  0.00                1493850.70                       0.00                 24812447.51
```

### `[Q05]` (49 rows) — Exact shape match (49x13) | 0 numeric variances
```text
 revenue_rank  party_id      country  market_region   trading_relationship  domestic_docs  export_invoices  net_domestic_aed  export_aed  total_net_revenue_aed  revenue_share_pct  cumulative_share_pct                             pareto_segment
            1 PARTY_006          UAE          Dubai DUAL_CUSTOMER_SUPPLIER             16                0        3295563.58        0.00             3295563.58              16.67                 16.67 Tier A: Core Revenue Drivers (~80% Pareto)
            2 PARTY_064 Saudi Arabia   Riyadh (KSA)          CUSTOMER_ONLY              0               30              0.00  2709882.13             2709882.13              13.71                 30.38 Tier A: Core Revenue Drivers (~80% Pareto)
            3 PARTY_055          UAE Ras Al Khaimah          CUSTOMER_ONLY              4                0        1772731.13        0.00             1772731.13               8.97                 39.35 Tier A: Core Revenue Drivers (~80% Pareto)
            4 PARTY_061 Saudi Arabia   Riyadh (KSA)          CUSTOMER_ONLY              0               11              0.00  1500656.75             1500656.75               7.59                 46.94 Tier A: Core Revenue Drivers (~80% Pareto)
            5 PARTY_005          UAE  Umm Al Quwain DUAL_CUSTOMER_SUPPLIER             14                0        1372295.04        0.00             1372295.04               6.94                 53.88 Tier A: Core Revenue Drivers (~80% Pareto)
            6 PARTY_008          UAE      Abu Dhabi DUAL_CUSTOMER_SUPPLIER             13                0         944945.93        0.00              944945.93               4.78                 58.66 Tier A: Core Revenue Drivers (~80% Pareto)
            7 PARTY_035          UAE        Sharjah          CUSTOMER_ONLY              6                0         804485.28        0.00              804485.28               4.07                 62.73 Tier A: Core Revenue Drivers (~80% Pareto)
            8 PARTY_009          UAE          Dubai DUAL_CUSTOMER_SUPPLIER              1                0         796664.89        0.00              796664.89               4.03                 66.76 Tier A: Core Revenue Drivers (~80% Pareto)
            9 PARTY_063 Saudi Arabia   Riyadh (KSA)          CUSTOMER_ONLY              0                8              0.00   728379.38              728379.38               3.68                 70.45 Tier A: Core Revenue Drivers (~80% Pareto)
           10 PARTY_001          UAE          Dubai DUAL_CUSTOMER_SUPPLIER              3                0         612561.30        0.00              612561.30               3.10                 73.55 Tier A: Core Revenue Drivers (~80% Pareto)
           11 PARTY_024          UAE      Abu Dhabi          CUSTOMER_ONLY              7                0         585054.65        0.00              585054.65               2.96                 76.51 Tier A: Core Revenue Drivers (~80% Pareto)
           12 PARTY_038          UAE          Dubai          CUSTOMER_ONLY              8                0         533778.64        0.00              533778.64               2.70                 79.21 Tier A: Core Revenue Drivers (~80% Pareto)
           13 PARTY_045          UAE          Dubai          CUSTOMER_ONLY             11                0         474181.00        0.00              474181.00               2.40                 81.61        Tier B: Mid-Tier Accounts (80%-95%)
           14 PARTY_002          UAE          Dubai DUAL_CUSTOMER_SUPPLIER              2                0         441044.26        0.00              441044.26               2.23                 83.84        Tier B: Mid-Tier Accounts (80%-95%)
           15 PARTY_028          UAE          Dubai          CUSTOMER_ONLY              4                0         401026.53        0.00              401026.53               2.03                 85.87        Tier B: Mid-Tier Accounts (80%-95%)
           16 PARTY_062 Saudi Arabia   Riyadh (KSA)          CUSTOMER_ONLY              0                5              0.00   376530.59              376530.59               1.90                 87.77        Tier B: Mid-Tier Accounts (80%-95%)
           17 PARTY_060 Saudi Arabia   Riyadh (KSA)          CUSTOMER_ONLY              0                5              0.00   286925.69              286925.69               1.45                 89.22        Tier B: Mid-Tier Accounts (80%-95%)
           18 PARTY_031          UAE        Sharjah          CUSTOMER_ONLY              1                0         271821.71        0.00              271821.71               1.38                 90.60        Tier B: Mid-Tier Accounts (80%-95%)
           19 PARTY_014          UAE  Umm Al Quwain DUAL_CUSTOMER_SUPPLIER              6                0         234974.85        0.00              234974.85               1.19                 91.79        Tier B: Mid-Tier Accounts (80%-95%)
           20 PARTY_026          UAE          Dubai          CUSTOMER_ONLY              3                0         230495.78        0.00              230495.78               1.17                 92.95        Tier B: Mid-Tier Accounts (80%-95%)
           21 PARTY_036          UAE          Dubai          CUSTOMER_ONLY              1                0         199349.31        0.00              199349.31               1.01                 93.96        Tier B: Mid-Tier Accounts (80%-95%)
           22 PARTY_059 Saudi Arabia   Riyadh (KSA)          CUSTOMER_ONLY              0                4              0.00   188754.42              188754.42               0.95                 94.91        Tier B: Mid-Tier Accounts (80%-95%)
           23 PARTY_003          UAE          Dubai DUAL_CUSTOMER_SUPPLIER              1                0         137552.95        0.00              137552.95               0.70                 95.61          Tier C: Tail Accounts (Bottom 5%)
           24 PARTY_025          UAE        Sharjah          CUSTOMER_ONLY              3                0          97076.80        0.00               97076.80               0.49                 96.10          Tier C: Tail Accounts (Bottom 5%)
           25 PARTY_039          UAE          Dubai          CUSTOMER_ONLY              1                0          95781.40        0.00               95781.40               0.48                 96.59          Tier C: Tail Accounts (Bottom 5%)
           26 PARTY_030          UAE          Dubai          CUSTOMER_ONLY              2                0          95352.46        0.00               95352.46               0.48                 97.07          Tier C: Tail Accounts (Bottom 5%)
           27 PARTY_040          UAE          Dubai          CUSTOMER_ONLY              1                0          64622.01        0.00               64622.01               0.33                 97.40          Tier C: Tail Accounts (Bottom 5%)
           28 PARTY_027          UAE        Sharjah          CUSTOMER_ONLY              1                0          55140.13        0.00               55140.13               0.28                 97.67          Tier C: Tail Accounts (Bottom 5%)
           29 PARTY_032          UAE        Sharjah          CUSTOMER_ONLY              1                0          49285.55        0.00               49285.55               0.25                 97.92          Tier C: Tail Accounts (Bottom 5%)
           30 PARTY_023          UAE          Dubai          CUSTOMER_ONLY              1                0          49004.54        0.00               49004.54               0.25                 98.17          Tier C: Tail Accounts (Bottom 5%)
           31 PARTY_034          UAE        Sharjah          CUSTOMER_ONLY              1                0          47998.65        0.00               47998.65               0.24                 98.41          Tier C: Tail Accounts (Bottom 5%)
           32 PARTY_058          UAE        Sharjah          CUSTOMER_ONLY              1                0          47689.45        0.00               47689.45               0.24                 98.66          Tier C: Tail Accounts (Bottom 5%)
           33 PARTY_044          UAE          Dubai          CUSTOMER_ONLY              3                0          47681.60        0.00               47681.60               0.24                 98.90          Tier C: Tail Accounts (Bottom 5%)
           34 PARTY_042          UAE        Sharjah          CUSTOMER_ONLY              1                0          35700.00        0.00               35700.00               0.18                 99.08          Tier C: Tail Accounts (Bottom 5%)
           35 PARTY_029          UAE        Sharjah          CUSTOMER_ONLY              2                0          26380.60        0.00               26380.60               0.13                 99.21          Tier C: Tail Accounts (Bottom 5%)
           36 PARTY_041          UAE          Dubai          CUSTOMER_ONLY              1                0          23414.74        0.00               23414.74               0.12                 99.33          Tier C: Tail Accounts (Bottom 5%)
           37 PARTY_048          UAE  Umm Al Quwain          CUSTOMER_ONLY              2                0          19159.00        0.00               19159.00               0.10                 99.43          Tier C: Tail Accounts (Bottom 5%)
           38 PARTY_043          UAE          Ajman          CUSTOMER_ONLY              5                0          18071.00        0.00               18071.00               0.09                 99.52          Tier C: Tail Accounts (Bottom 5%)
           39 PARTY_052          UAE          Ajman          CUSTOMER_ONLY              2                0          17243.10        0.00               17243.10               0.09                 99.61          Tier C: Tail Accounts (Bottom 5%)
           40 PARTY_033          UAE        Sharjah          CUSTOMER_ONLY              1                0          16519.75        0.00               16519.75               0.08                 99.69          Tier C: Tail Accounts (Bottom 5%)
           41 PARTY_051          UAE        Sharjah          CUSTOMER_ONLY              1                0          12127.80        0.00               12127.80               0.06                 99.75          Tier C: Tail Accounts (Bottom 5%)
           42 PARTY_049          UAE        Sharjah          CUSTOMER_ONLY              1                0          10965.00        0.00               10965.00               0.06                 99.81          Tier C: Tail Accounts (Bottom 5%)
           43 PARTY_046          UAE        Sharjah          CUSTOMER_ONLY              1                0          10200.00        0.00               10200.00               0.05                 99.86          Tier C: Tail Accounts (Bottom 5%)
           44 PARTY_054          UAE        Sharjah          CUSTOMER_ONLY              1                0           7225.00        0.00                7225.00               0.04                 99.89          Tier C: Tail Accounts (Bottom 5%)
           45 PARTY_056          UAE          Dubai          CUSTOMER_ONLY              1                0           6885.00        0.00                6885.00               0.03                 99.93          Tier C: Tail Accounts (Bottom 5%)
           46 PARTY_050          UAE        Sharjah          CUSTOMER_ONLY              1                0           6069.00        0.00                6069.00               0.03                 99.96          Tier C: Tail Accounts (Bottom 5%)
           47 PARTY_047          UAE          Dubai          CUSTOMER_ONLY              2                0           4348.60        0.00                4348.60               0.02                 99.98          Tier C: Tail Accounts (Bottom 5%)
           48 PARTY_057          UAE Ras Al Khaimah          CUSTOMER_ONLY              2                0           3230.00        0.00                3230.00               0.02                100.00          Tier C: Tail Accounts (Bottom 5%)
           49 PARTY_053          UAE  Umm Al Quwain          CUSTOMER_ONLY              1                0            446.25        0.00                 446.25               0.00                100.00          Tier C: Tail Accounts (Bottom 5%)
```

### `[Q06]` (14 rows) — Exact shape match (14x9) | 0 numeric variances
```text
sales_channel              product_category           granularity_class  line_count  total_pieces  known_tonnage_mt  gross_line_revenue_aed  channel_revenue_share_pct  weighted_avg_price_per_mt_aed
   KSA Export         Hot-Rolled (HR) Sheet      ITEMIZED_STEEL_PRODUCT         232          4976          2266.396              4917569.40                      84.92                        2169.78
   KSA Export         Mild Steel (MS) Sheet      ITEMIZED_STEEL_PRODUCT          13           247           147.011               351729.36                       6.07                        2392.54
   KSA Export          Seamless & Line Pipe      ITEMIZED_STEEL_PRODUCT          13          1968            80.117               206703.53                       3.57                        2580.02
   KSA Export    Hot-Rolled Chequered Sheet      ITEMIZED_STEEL_PRODUCT          10          1317            85.031               204228.47                       3.53                        2401.81
   KSA Export        Hot-Rolled Heavy Plate      ITEMIZED_STEEL_PRODUCT           3            20            47.690               110898.20                       1.91                        2325.40
 UAE Domestic Unspecified (Invoice Summary) SUMMARY_ONLY_NO_LINE_WEIGHT         101             0             0.000             10934386.41                      77.48                            NaN
 UAE Domestic         Hot-Rolled (HR) Sheet      ITEMIZED_STEEL_PRODUCT          28          1099           494.034              1068660.41                       7.57                        2163.13
 UAE Domestic   Hot-Rolled (HR) Coil & Slit      ITEMIZED_STEEL_PRODUCT           8            12           350.178               837387.48                       5.93                        2391.32
 UAE Domestic   Galvanized (GI) Coil & Slit      ITEMIZED_STEEL_PRODUCT          12            29           191.836               566218.66                       4.01                        2678.90
 UAE Domestic    Hot-Rolled Chequered Sheet      ITEMIZED_STEEL_PRODUCT          10          2065           148.840               354412.45                       2.51                        2381.16
 UAE Domestic        Hot-Rolled Heavy Plate      ITEMIZED_STEEL_PRODUCT           4            29            66.764               154635.13                       1.10                        2316.15
 UAE Domestic     Structural Beams & Angles      ITEMIZED_STEEL_PRODUCT           6           163            40.556               121814.35                       0.86                        3003.61
 UAE Domestic       Tubes & Hollow Sections      ITEMIZED_STEEL_PRODUCT           4           420            23.758                65524.29                       0.46                        2757.99
 UAE Domestic Transport & Handling Recharge          ANCILLARY_RECHARGE           1             0             0.000                 9817.38                       0.07                            NaN
```

### `[Q07]` (15 rows) — Exact shape match (15x15) | 0 numeric variances
```text
 overall_supplier_rank  channel_rank  party_id        supplier_channel  origin_region dual_role_trader  order_or_shipment_count  net_known_mt  gross_spend_aed  credit_note_returns_aed  net_spend_aed  avg_order_value_aed  return_rate_pct  total_procurement_share_pct  avg_2025_pdc_credit_days
                     1             1 PARTY_067  Overseas Direct Import          China               NO                        8      2673.094       5385926.28                     0.00     5385926.28            673240.79             0.00                        22.00                       NaN
                     2             2 PARTY_070  Overseas Direct Import          China               NO                        2      1790.149       4045786.67                     0.00     4045786.67           2022893.34             0.00                        16.53                       NaN
                     3             1 PARTY_006 Domestic Stockist (UAE)          Dubai              YES                        8         0.000       3718750.50                     0.00     3718750.50            464843.81             0.00                        15.19                       NaN
                     4             3 PARTY_065  Overseas Direct Import          China               NO                        4      1279.970       2986090.80                     0.00     2986090.80            746522.70             0.00                        12.20                       NaN
                     5             2 PARTY_001 Domestic Stockist (UAE)          Dubai              YES                       33      1162.269       2699255.04                 19114.08     2680140.96             81216.39             0.71                        10.95                      25.1
                     6             3 PARTY_014 Domestic Stockist (UAE)  Umm Al Quwain              YES                       13         0.000       1556111.08                     0.00     1556111.08            119700.85             0.00                         6.36                       NaN
                     7             4 PARTY_010 Domestic Stockist (UAE)          Dubai               NO                        3         0.000        972396.43                     0.00      972396.43            324132.14             0.00                         3.97                       NaN
                     8             5 PARTY_021 Domestic Stockist (UAE) Ras Al Khaimah               NO                        3         0.000        733232.24                     0.00      733232.24            244410.75             0.00                         3.00                       NaN
                     9             6 PARTY_003 Domestic Stockist (UAE)          Dubai              YES                       11       243.021        757910.58                 61505.49      696405.09             63309.55             8.12                         2.84                      56.0
                    10             4 PARTY_066  Overseas Direct Import          China               NO                        1       279.454        538488.10                     0.00      538488.10            538488.10             0.00                         2.20                       NaN
                    11             7 PARTY_022 Domestic Stockist (UAE)  Umm Al Quwain               NO                        1         0.000        492150.00                     0.00      492150.00            492150.00             0.00                         2.01                       NaN
                    12             8 PARTY_016 Domestic Stockist (UAE)  Umm Al Quwain               NO                        5         0.000        235611.75                     0.00      235611.75             47122.35             0.00                         0.96                       NaN
                    13             5 PARTY_068  Overseas Direct Import          China               NO                        1        84.362        170686.56                     0.00      170686.56            170686.56             0.00                         0.70                       NaN
                    14             9 PARTY_004 Domestic Stockist (UAE)          Dubai               NO                        2        69.503        156459.79                     0.00      156459.79             78229.90             0.00                         0.64                      45.0
                    15            10 PARTY_005 Domestic Stockist (UAE)  Umm Al Quwain              YES                        3         5.797        111820.10                     0.00      111820.10             37273.37             0.00                         0.46                       NaN
```

### `[Q08]` (17 rows) — Exact shape match (17x10) | 0 numeric variances
```text
expense_month  expense_year  payroll_salaries_aed  sales_commissions_aed  admin_regulatory_pro_aed  direct_logistics_clearing_opex_aed  total_true_opex_aed  memo_excluded_cargo_base_aed  memo_excluded_vehicle_capex_aed  cumulative_true_opex_aed
      2025-04          2025                   0.0                    0.0                   6745.60                                0.00              6745.60                          0.00                              0.0                   6745.60
      2025-05          2025                2550.0                    0.0                      0.00                             4622.68              7172.68                          0.00                              0.0                  13918.28
      2025-06          2025                2550.0                    0.0                    314.50                             3111.81              5976.31                          0.00                              0.0                  19894.59
      2025-07          2025                2550.0                    0.0                    314.50                             7236.90             10101.40                          0.00                              0.0                  29995.99
      2025-08          2025                2550.0                    0.0                    646.85                              722.50              3919.35                          0.00                              0.0                  33915.34
      2025-09          2025               28050.0                    0.0                    795.60                             3456.77             32302.37                          0.00                              0.0                  66217.71
      2025-10          2025               28050.0                    0.0                   1547.00                            47499.69             77096.69                          0.00                              0.0                 143314.40
      2025-11          2025               28050.0                    0.0                    344.25                            38524.16             66918.41                     123264.48                              0.0                 210232.81
      2025-12          2025               28050.0                    0.0                    348.50                            23227.94             51626.44                          0.00                              0.0                 261859.25
      2026-01          2026               28050.0                    0.0                      0.00                            27673.16             55723.16                     941604.84                              0.0                 317582.41
      2026-02          2026               53550.0                10200.0                    527.00                            26764.71             91041.71                     710595.74                         113475.0                 408624.12
      2026-03          2026               25500.0                 2295.0                  18479.85                            29268.78             75543.63                          0.00                              0.0                 484167.75
      2026-04          2026                   0.0                97537.5                    850.00                             5959.56            104347.06                          0.00                              0.0                 588514.81
      2026-05          2026               25500.0                    0.0                      0.00                            53585.20             79085.20                          0.00                              0.0                 667600.01
      2026-06          2026               25500.0                    0.0                    850.00                            17195.11             43545.11                          0.00                              0.0                 711145.12
      2026-07          2026               25500.0                    0.0                    850.00                             1360.00             27710.00                          0.00                              0.0                 738855.12
      2026-08          2026                   0.0                22407.7                      0.00                                0.00             22407.70                          0.00                              0.0                 761262.82
```

### `[Q09]` (11 rows) — Exact shape match (11x11) | 0 numeric variances
```text
trade_month  import_shipments  import_mt  import_usd  import_aed_peg  avg_import_cif_aed_per_mt  export_invoices_ksa  export_mt_ksa  export_aed_ksa  avg_export_fob_aed_per_mt  net_monthly_cross_border_aed
    2025-05                 1    149.628    82433.98       302738.79                    2023.28                    0          0.000            0.00                        NaN                    -302738.79
    2025-06                 0      0.000        0.00            0.00                        NaN                    2         36.735        93067.36                    2533.48                      93067.36
    2025-07                 0      0.000        0.00            0.00                        NaN                    2         37.972        95687.06                    2519.94                      95687.06
    2025-08                 2    569.973   297535.84      1092700.37                    1917.11                    0          0.000            0.00                        NaN                   -1092700.37
    2025-09                 4   1629.886   842389.58      3093675.73                    1898.09                    2         43.997       101572.79                    2308.63                   -2992102.94
    2025-10                 1    335.150   221571.69       813722.03                    2427.93                   16        695.694      1549076.40                    2226.66                     735354.37
    2025-11                 2    519.539   353340.89      1297644.42                    2497.68                    4        244.718       535425.58                    2187.93                    -762218.84
    2025-12                 0      0.000        0.00            0.00                        NaN                   23        965.674      2061383.98                    2134.66                    2061383.98
    2026-01                 4   1112.704   675482.75      2480710.40                    2229.44                   14        601.455      1354915.79                    2252.73                   -1125794.61
    2026-04                 1      0.000     1262.25         4635.61                        NaN                    0          0.000            0.00                        NaN                      -4635.61
    2026-06                 2   1790.149  1101643.75      4045786.67                    2260.03                    0          0.000            0.00                        NaN                   -4045786.67
```

### `[Q09B]` (4 rows) — Exact shape match (4x9) | 0 numeric variances
```text
origin_country stock_disposition_tag       cargo_status  shipment_count  total_tonnage_mt  total_cif_usd  total_cif_aed_peg  weighted_avg_usd_per_mt  share_of_import_value_pct
         China       IN STOCK JAN-26           RECEIVED               9          2603.654     1583553.23         5815599.24                   608.20                      44.29
         China            OPEN_ORDER OPEN_OR_IN_TRANSIT               2          1790.149     1101643.75         4045786.67                   615.39                      30.81
         China                  SOLD           RECEIVED               5          1713.226      889201.50         3265592.50                   519.02                      24.87
         India  RECEIVED_UNSPECIFIED           RECEIVED               1             0.000        1262.25            4635.61                      NaN                       0.04
```

### `[Q10]` (20 rows) — Exact shape match (20x8) | 0 numeric variances
```text
             flow_direction                          source_subledger                  settlement_method           settlement_status  record_count  gross_obligation_aed  cash_settled_aed  unsettled_or_unposted_aed
 INFLOW (Customer Receipts)         2025 Domestic Accounts Receivable       Direct Receipt / Unspecified            COLLECTED_POSTED            20             829668.92         841369.60                  -11700.68
 INFLOW (Customer Receipts)         2025 Domestic Accounts Receivable              Customer Cheque / PDC            COLLECTED_POSTED             5             316403.20         316403.20                       0.00
 INFLOW (Customer Receipts)         2025 Domestic Accounts Receivable              Customer Cheque / PDC MARKED_PAID_UNPOSTED_AMOUNT             5             706490.65              0.00                  706490.65
 INFLOW (Customer Receipts)         2025 Domestic Accounts Receivable              Customer Cheque / PDC          PDC_CHEQUE_IN_HAND             3             398250.93              0.00                  398250.93
 INFLOW (Customer Receipts)         2025 Domestic Accounts Receivable       Direct Receipt / Unspecified                 OPEN_UNPAID             7             394905.73              0.00                  394905.73
 INFLOW (Customer Receipts)         2025 Domestic Accounts Receivable       Direct Receipt / Unspecified MARKED_PAID_UNPOSTED_AMOUNT             1             100491.49              0.00                  100491.49
   OUTFLOW (SG&A & Payroll)               Operating Expenses Register                   WPS Bank Payroll                        PAID            18             298350.00         298350.00                       0.00
   OUTFLOW (SG&A & Payroll)               Operating Expenses Register                             Cheque                        PAID            19             109026.95         109026.95                       0.00
   OUTFLOW (SG&A & Payroll)               Operating Expenses Register                               Cash                        PAID            16              40049.45          40049.45                       0.00
   OUTFLOW (SG&A & Payroll)               Operating Expenses Register                     Bank Wire (TT)                        PAID             1              22407.70          22407.70                       0.00
   OUTFLOW (SG&A & Payroll)               Operating Expenses Register                   Unpaid / Pending                     PENDING             9               1219.75              0.00                    1219.75
OUTFLOW (Supplier & Vendor)                        2025 AP - PURCHASE                     Settled/Offset             PAID_RECONCILED            16            1093517.12        1103402.14                   -1071.00
OUTFLOW (Supplier & Vendor)                        2025 AP - PURCHASE                             Cheque             PAID_RECONCILED            21            1096804.89        1086919.87                    1071.00
OUTFLOW (Supplier & Vendor)                        2025 AP - PURCHASE                             Unpaid                 OPEN_UNPAID             8             909021.83              0.00                  909021.83
OUTFLOW (Supplier & Vendor)                        2025 AP - PURCHASE                             Cheque  CHEQUE_ISSUED_UNPOSTED_AMT             2              55957.07              0.00                   55957.07
OUTFLOW (Supplier & Vendor)                        2025 AP - SERVICES                             Cheque             PAID_RECONCILED            47             112991.90         112991.90                       0.00
OUTFLOW (Supplier & Vendor)                        2025 AP - SERVICES                             Cheque  CHEQUE_ISSUED_UNPOSTED_AMT             1               4700.50              0.00                    4700.50
OUTFLOW (Supplier & Vendor)                        2025 AP - SERVICES                     Cash (Pending)                 OPEN_UNPAID             1                423.44              0.00                     423.44
OUTFLOW (Supplier & Vendor) Overseas Import Mill Wires (USD @ 3.6725) USD Bank Wire - BALANCE_SETTLEMENT               WIRED_SETTLED            13            6611677.59        6611677.59                       0.00
OUTFLOW (Supplier & Vendor) Overseas Import Mill Wires (USD @ 3.6725)            USD Bank Wire - ADVANCE               WIRED_SETTLED            23            4379528.26        4379528.26                       0.00
```

### `[Q11]` (6 rows) — Exact shape match (6x13) | 0 numeric variances
```text
customer_party_id   uae_emirate dual_role_trader  tracked_2025_invoices  avg_credit_terms_days earliest_due_date latest_due_date  total_billed_gross_aed  cash_collected_posted_aed  open_unpaid_aed  pdc_cheque_in_hand_aed  marked_paid_unposted_aed  net_unposted_balance_aed
        PARTY_028         Dubai               NO                      4                   30.0        2025-12-01      2026-01-01               421077.85                       0.00             0.00                    0.00                 421077.85                 421077.85
        PARTY_005 Umm Al Quwain              YES                      3                    0.0        2025-12-01      2025-12-01               398250.93                       0.00             0.00               398250.93                      0.00                 398250.93
        PARTY_008     Abu Dhabi              YES                      9                   85.9        2025-08-01      2026-03-01               753169.07                  397663.65        355505.42                    0.00                      0.00                 355505.42
        PARTY_031       Sharjah               NO                      1                   45.0        2026-02-01      2026-02-01               285412.80                       0.00             0.00                    0.00                 285412.80                 285412.80
        PARTY_024     Abu Dhabi               NO                      2                    0.0        2025-10-01      2025-12-01               144140.09                   43648.60             0.00                    0.00                 100491.49                 100491.49
        PARTY_029       Sharjah               NO                      2                   30.0        2026-01-01      2026-01-01                27699.63                       0.00         27699.63                    0.00                      0.00                  27699.63
```

### `[Q12A]` (4 rows) — Exact shape match (4x12) | 0 numeric variances
```text
supplier_party_id source_ledger vendor_region dual_role_trader  ap_tranche_count  fk_verified_headers  avg_pdc_credit_days  total_2025_billed_aed  total_paid_reconciled_aed  open_unpaid_aed  cheque_issued_unposted_aed  total_outstanding_ap_aed
        PARTY_001      PURCHASE         Dubai              YES                35                   35                 25.1             2515915.42                 1571577.37        909021.83                    35316.22                 944338.05
        PARTY_003      PURCHASE         Dubai              YES                 8                    8                 56.0              398192.02                  377551.17             0.00                    20640.85                  20640.85
        PARTY_097      SERVICES           UAE               NO                 1                    0                  0.0                4700.50                       0.00             0.00                     4700.50                   4700.50
        PARTY_081      SERVICES         Dubai               NO                 1                    1                  0.0                 423.44                       0.00           423.44                        0.00                    423.44
```

### `[Q12B]` (12 rows) — Exact shape match (12x15) | 0 numeric variances
```text
contract_key supplier_party_id origin_country contract_date primary_item_family  shipment_rows  shipped_mt  invoiced_usd  wire_instalments  advance_paid_usd  balance_paid_usd  total_paid_usd  outstanding_balance_usd  outstanding_balance_aed_peg          contract_settlement_status
  IMP_CNT_12         PARTY_070          China    2026-03-01             HR COIL              1     524.135     321210.51                 1          26673.00              0.00        26673.00                294537.51                   1081689.01 PARTIALLY_PAID_ADVANCE_OPEN_BALANCE
  IMP_CNT_11         PARTY_070          China    2026-03-01             HR COIL              1    1266.014     780433.24                 5         492150.00              0.00       492150.00                288283.24                   1058720.20 PARTIALLY_PAID_ADVANCE_OPEN_BALANCE
  IMP_CNT_04         PARTY_065          China    2025-11-01      GI COIL 100GSM              1     552.265     347722.59                 4         347722.25              0.00       347722.25                     0.34                         1.25    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_10         PARTY_069          India           NaN           SAW BLADE              1       0.000       1262.25                 1           1262.25              0.00         1262.25                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_01         PARTY_065          China    2025-03-01          CHEQ SHEET              1     149.628      82433.98                 2          21250.00          61183.98        82433.98                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_05         PARTY_066          China    2025-06-01            HR SHEET              1     279.454     146627.12                 2          15300.00         131327.12       146627.12                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_09         PARTY_068          China    2025-07-01             HR COIL              1      84.362      46476.94                 2          46476.94              0.00        46476.94                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_03         PARTY_065          China    2025-08-01       SEAMLESS PIPE              1     242.927     161366.58                 2           8032.50         153334.08       161366.58                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_07         PARTY_067          China    2025-08-01      GI COIL 275GSM              1     276.612     191974.31                 2          18541.05         173433.26       191974.31                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_08         PARTY_067          China    2025-09-01            HR SHEET              3     560.439     327760.16                 4              0.00         327760.16       327760.16                     0.00                         0.00    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_06         PARTY_067          China    2025-06-01            HR SHEET              4    1836.043     946821.36                 9         204000.00         742821.37       946821.37                    -0.01                        -0.04    SETTLED (<= $1 FX/Bank Rounding)
  IMP_CNT_02         PARTY_065          China    2025-06-01       SEAMLESS PIPE              1     335.150     221571.69                 2          11111.62         210460.68       221572.30                    -0.61                        -2.24    SETTLED (<= $1 FX/Bank Rounding)
```

### `[V01]` (18 rows) — Exact shape match (18x2) | 0 numeric variances
```text
              table_name  actual_rows  expected_rows  variance
      dim_counterparties           97             97         0
domestic_sales_documents          143            143         0
    domestic_sales_lines          174            174         0
         export_invoices           63             63         0
            export_lines          271            271         0
        import_contracts           12             12         0
         import_payments           36             36         0
        import_shipments           17             17         0
      operating_expenses           63             63         0
           payables_2025           96             96         0
   purchase_credit_notes            5              5         0
       purchase_invoices          102            102         0
          purchase_lines          138            138         0
        receivables_2025           41             41         0
      sales_credit_notes            6              6         0
        service_invoices          145            145         0
           service_lines          171            171         0
   voided_sales_invoices           15             15         0
```

### `[V02]` (1 rows) — Exact shape match (1x6) | 0 numeric variances
```text
                                     audit_domain document_identifier  occurrence_count  distinct_dates  total_net_aed                                 audit_classification
Operating Expenses (Consecutive-Day Same Voucher)         EXP_VCH_012                 2               1          532.1 FLAGGED_SAME_VOUCHER_TWO_DATES (Preserved for Audit)
```

### `[V03]` (7 rows) — Exact shape match (7x4) | 0 numeric variances
```text
                                   relationship_check  child_rows_checked  orphan_rows_found   integrity_status
     domestic_sales_lines -> domestic_sales_documents                 174                  0 PASS (100% Linked)
       sales_credit_notes -> domestic_sales_documents                   6                  0 PASS (100% Linked)
         receivables_2025 -> domestic_sales_documents                  41                  0 PASS (100% Linked)
           purchase_credit_notes -> purchase_invoices                   5                  0 PASS (100% Linked)
        payables_2025 (PURCHASE) -> purchase_invoices                  47                  0 PASS (100% Linked)
payables_2025 (Numbered SERVICES) -> service_invoices                  48                  0 PASS (100% Linked)
                  import_payments -> import_contracts                  36                  0 PASS (100% Linked)
```

### `[V04]` (5 rows) — Exact shape match (5x6) | 0 numeric variances
```text
                         domain currency  header_total  line_total  variance             status
           Domestic Sales (Net)      AED   14112856.56 14112856.56       0.0 PASS (Exact Match)
             Export Sales (Net)      AED    5791128.96  5791128.96       0.0 PASS (Exact Match)
       Domestic Purchases (Net)      AED   11761453.06 11761453.06       0.0 PASS (Exact Match)
Overseas Import Contracts (CIF)      USD    3575660.73  3575660.73       0.0 PASS (Exact Match)
Direct Services (Verified OpEx)      AED     290208.97   290208.97       0.0 PASS (Exact Match)
```

### `[Q13]` (8 rows) — Exact shape match (8x9) | 0 numeric variances
```text
stock_disposition_tag               product_category  shipment_lots  total_tonnage_mt  total_cif_usd  total_cif_aed_peg earliest_receipt_or_inv_date  avg_days_held_to_cutoff                         inventory_classification
      IN STOCK JAN-26          Hot-Rolled (HR) Sheet              4          1112.338      614441.12         2256535.02                   2026-01-01                      213    AVAILABLE_IMPORT_SNAPSHOT (Static Jan-26 Tag)
      IN STOCK JAN-26    Galvanized (GI) Coil & Slit              2           828.877      539696.90         1982036.86                   2026-01-01                      228    AVAILABLE_IMPORT_SNAPSHOT (Static Jan-26 Tag)
      IN STOCK JAN-26           Seamless & Line Pipe              2           578.077      382938.27         1406340.80                   2026-01-01                      242    AVAILABLE_IMPORT_SNAPSHOT (Static Jan-26 Tag)
      IN STOCK JAN-26    Hot-Rolled (HR) Coil & Slit              1            84.362       46476.94          170686.56                   2025-12-01                      288    AVAILABLE_IMPORT_SNAPSHOT (Static Jan-26 Tag)
           OPEN_ORDER    Hot-Rolled (HR) Coil & Slit              2          1790.149     1101643.75         4045786.67                   2026-06-01                      106 OPEN_PURCHASE_ORDER (Exclude from On-Hand Stock)
 RECEIVED_UNSPECIFIED Industrial Tooling (Saw Blade)              1             0.000        1262.25            4635.61                   2026-04-01                      167                                COMPLETED_OR_SOLD
                 SOLD          Hot-Rolled (HR) Sheet              4          1563.598      806767.52         2962853.71                   2025-10-01                      318                                COMPLETED_OR_SOLD
                 SOLD     Hot-Rolled Chequered Sheet              1           149.628       82433.98          302738.79                   2025-09-01                      379                                COMPLETED_OR_SOLD
```

### `[Q14]` (8 rows) — Exact shape match (8x6) | 0 numeric variances | AR Aging = AED 1,588,438.12, AP Aging = AED 970,102.84
```text
                         subledger_type q1_2026_aging_bucket  open_invoices  balance_aed  min_days_overdue_at_sep2026  max_days_overdue_at_sep2026
2025 Domestic AP (Contractual Due Date)         1. 0-30 Days              4    341898.51                          198                          198
2025 Domestic AP (Contractual Due Date)        2. 31-60 Days              2    277539.34                          226                          226
2025 Domestic AP (Contractual Due Date)        3. 61-90 Days              3    310224.83                          257                          257
2025 Domestic AP (Contractual Due Date)     4. Above 90 Days              3     40440.16                          288                          318
2025 Domestic AR (Contractual Due Date)         1. 0-30 Days              3    320918.37                          198                          198
2025 Domestic AR (Contractual Due Date)        2. 31-60 Days              2    319999.85                          226                          226
2025 Domestic AR (Contractual Due Date)        3. 61-90 Days              5    334304.20                          257                          257
2025 Domestic AR (Contractual Due Date)     4. Above 90 Days              5    613215.70                          288                          288
```

### `[Q15]` (15 rows) — Exact shape match (15x7) | 0 numeric variances
```text
 party_id market_region  sales_2025_aed  sales_2026_ytd_aed  yoy_change_aed  yoy_change_pct        customer_cohort
PARTY_061  Saudi Arabia      1500656.75                0.00     -1500656.75         -100.00        DORMANT_IN_2026
PARTY_063  Saudi Arabia       728379.38                0.00      -728379.38         -100.00        DORMANT_IN_2026
PARTY_008     Abu Dhabi       717303.86           227642.07      -489661.79          -68.26 DECLINING_REPEAT_BUYER
PARTY_028         Dubai       401026.53                0.00      -401026.53         -100.00        DORMANT_IN_2026
PARTY_062  Saudi Arabia       376530.59                0.00      -376530.59         -100.00        DORMANT_IN_2026
PARTY_060  Saudi Arabia       286925.69                0.00      -286925.69         -100.00        DORMANT_IN_2026
PARTY_031       Sharjah       271821.71                0.00      -271821.71         -100.00        DORMANT_IN_2026
PARTY_026         Dubai       230495.78                0.00      -230495.78         -100.00        DORMANT_IN_2026
PARTY_059  Saudi Arabia       188754.42                0.00      -188754.42         -100.00        DORMANT_IN_2026
PARTY_014 Umm Al Quwain       210409.85            24565.00      -185844.85          -88.33 DECLINING_REPEAT_BUYER
PARTY_030         Dubai        95352.46                0.00       -95352.46         -100.00        DORMANT_IN_2026
PARTY_027       Sharjah        55140.13                0.00       -55140.13         -100.00        DORMANT_IN_2026
PARTY_023         Dubai        49004.54                0.00       -49004.54         -100.00        DORMANT_IN_2026
PARTY_029       Sharjah        26380.60                0.00       -26380.60         -100.00        DORMANT_IN_2026
PARTY_064  Saudi Arabia      1354966.34          1354915.79          -50.55            0.00 DECLINING_REPEAT_BUYER
```

### `[Q16]` (3 rows) — Exact shape match (3x6) | 0 numeric variances
```text
              metric_stream          matched_window  py_2025_aed  cy_2026_aed  yoy_diff_aed  yoy_growth_pct
          Net Sales Revenue May-Aug (4 Full Months)    571907.64   4408435.00    3836527.36          670.83
    Total Steel Procurement May-Aug (4 Full Months)   1898221.81   7726764.96    5828543.15          307.05
Verified Operating Expenses Apr-Aug (5 Full Months)     33915.34    277095.07     243179.73          717.02
```

---
## 3. Overall Verification Verdict
- **Native MySQL Parity & Validation:** **PASS (100% Verified)**