// ============================================================================
// Power BI Desktop - Power Query M Star-Schema Loader
// Project: End-to-End Steel Company Business & Financial Performance Analytics
// ============================================================================
// How to use in Power BI Desktop:
//   1. Home -> Transform Data -> Manage Parameters -> New Parameter:
//      Name: pModelFolder
//      Type: Text
//      Current Value: C:\path\to\repo\dashboard\powerbi_model
//   2. Create a Blank Query named `fnLoadCsv`, open Advanced Editor, and paste
//      Section 1 below.
//   3. Create 7 Blank Queries matching the 7 table names below and paste their
//      one-line expressions from Section 2.
// ============================================================================

// ----------------------------------------------------------------------------
// SECTION 1: Reusable CSV Helper Function (`fnLoadCsv`)
// ----------------------------------------------------------------------------
let
    fnLoadCsv = (fileName as text, columnTypes as list) as table =>
        let
            FullPath = Text.TrimEnd(pModelFolder, {"/", "\"}) & "/" & fileName,
            Source = Csv.Document(
                File.Contents(FullPath),
                [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
            ),
            PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
            TypedTable = Table.TransformColumnTypes(PromotedHeaders, columnTypes, "en-US")
        in
            TypedTable
in
    fnLoadCsv


// ----------------------------------------------------------------------------
// SECTION 2: 7 Star-Schema Queries (Create one query per block)
// ----------------------------------------------------------------------------

// [Query 1: dim_calendar] (Mark as Date Table on `date` after loading!)
// fnLoadCsv("dim_calendar.csv", {
//     {"date", type date}, {"year", Int64.Type}, {"quarter", type text},
//     {"year_quarter", type text}, {"month_num", Int64.Type}, {"month_name", type text},
//     {"year_month", type text}, {"year_month_sort", Int64.Type}, {"month_start_date", type date},
//     {"is_active_data_window", Int64.Type}, {"is_partial_month_sep2026", Int64.Type},
//     {"period_status", type text}
// })

// [Query 2: dim_counterparty]
// fnLoadCsv("dim_counterparty.csv", {
//     {"party_id", type text}, {"party_display_name", type text}, {"primary_role", type text},
//     {"is_customer", Int64.Type}, {"is_domestic_supplier", Int64.Type},
//     {"is_overseas_supplier", Int64.Type}, {"is_service_vendor", Int64.Type},
//     {"is_expense_payee", Int64.Type}, {"is_dual_role_trader", Int64.Type},
//     {"country", type text}, {"uae_emirate", type text},
//     {"raw_spelling_variants_merged", Int64.Type}, {"dual_role_label", type text}
// })

// [Query 3: dim_product_category]
// fnLoadCsv("dim_product_category.csv", {
//     {"product_category", type text}, {"product_group", type text}, {"is_itemized_steel", Int64.Type}
// })

// [Query 4: fact_sales_unified]
// fnLoadCsv("fact_sales_unified.csv", {
//     {"sales_fact_id", type text}, {"txn_date", type date}, {"document_no", type text},
//     {"transaction_type", type text}, {"sales_channel", type text}, {"party_id", type text},
//     {"destination_country", type text}, {"destination_region", type text},
//     {"product_category", type text}, {"qty_pcs", Int64.Type}, {"qty_mt", type number},
//     {"net_revenue_aed", Currency.Type}, {"vat_aed", Currency.Type},
//     {"gross_revenue_aed", Currency.Type}, {"is_return_cn", Int64.Type}
// })

// [Query 5: fact_procurement_unified]
// fnLoadCsv("fact_procurement_unified.csv", {
//     {"proc_fact_id", type text}, {"txn_date", type date}, {"document_no", type text},
//     {"contract_key", type text}, {"transaction_type", type text},
//     {"procurement_channel", type text}, {"party_id", type text},
//     {"origin_country", type text}, {"origin_region", type text},
//     {"product_category", type text}, {"stock_disposition", type text},
//     {"cargo_status", type text}, {"received_date", type date},
//     {"qty_mt", type number}, {"native_currency", type text},
//     {"net_native_amount", Currency.Type}, {"net_purchases_aed", Currency.Type},
//     {"input_vat_aed", Currency.Type}, {"gross_purchases_aed", Currency.Type},
//     {"import_usd_amount", Currency.Type}
// })

// [Query 6: fact_expenses_unified]
// fnLoadCsv("fact_expenses_unified.csv", {
//     {"expense_fact_id", type text}, {"txn_date", type date}, {"document_no", type text},
//     {"party_id", type text}, {"cost_pool", type text}, {"expense_category", type text},
//     {"accounting_treatment", type text}, {"payment_method", type text},
//     {"payment_status", type text}, {"raw_billed_net_aed", Currency.Type},
//     {"verified_opex_aed", Currency.Type}, {"passthrough_cargo_base_aed", Currency.Type},
//     {"capex_fixed_asset_aed", Currency.Type}, {"vat_aed", Currency.Type}
// })

// [Query 7: fact_payments_and_balances]
// fnLoadCsv("fact_payments_and_balances.csv", {
//     {"payment_fact_id", type text}, {"txn_date", type date}, {"inv_date", type date},
//     {"due_date", type date}, {"has_contractual_due_date", Int64.Type},
//     {"flow_type", type text}, {"subledger", type text},
//     {"party_id", type text}, {"document_no", type text}, {"payment_method", type text},
//     {"settlement_status", type text}, {"billed_obligation_aed", Currency.Type},
//     {"payments_received_aed", Currency.Type}, {"payments_made_aed", Currency.Type},
//     {"outstanding_receivable_aed", Currency.Type}, {"outstanding_payable_aed", Currency.Type}
// })
