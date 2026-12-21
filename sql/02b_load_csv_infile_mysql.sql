-- ============================================================================
-- MySQL 8.0+ Bulk CSV Loader (`LOAD DATA LOCAL INFILE`)
-- Usage (from project root): mysql --local-infile=1 -u root -p steel_company_analytics < sql/02b_load_csv_infile_mysql.sql
-- ============================================================================
USE steel_company_analytics;
SET GLOBAL local_infile = 1;

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/dim_counterparties.csv'
INTO TABLE `dim_counterparties`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`party_id`, @`party_display_name`, @`primary_role`, @`is_customer`, @`is_domestic_supplier`, @`is_overseas_supplier`, @`is_service_vendor`, @`is_expense_payee`, @`is_dual_role_trader`, @`country`, @`uae_emirate`, @`raw_spelling_variants_merged`)
SET
    `party_id` = NULLIF(@`party_id`, ''),
    `party_display_name` = NULLIF(@`party_display_name`, ''),
    `primary_role` = NULLIF(@`primary_role`, ''),
    `is_customer` = NULLIF(@`is_customer`, ''),
    `is_domestic_supplier` = NULLIF(@`is_domestic_supplier`, ''),
    `is_overseas_supplier` = NULLIF(@`is_overseas_supplier`, ''),
    `is_service_vendor` = NULLIF(@`is_service_vendor`, ''),
    `is_expense_payee` = NULLIF(@`is_expense_payee`, ''),
    `is_dual_role_trader` = NULLIF(@`is_dual_role_trader`, ''),
    `country` = NULLIF(@`country`, ''),
    `uae_emirate` = NULLIF(@`uae_emirate`, ''),
    `raw_spelling_variants_merged` = NULLIF(@`raw_spelling_variants_merged`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/purchase_invoices.csv'
INTO TABLE `purchase_invoices`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`purchase_invoice_id`, @`supplier_party_id`, @`supplier_inv_no`, @`supplier_emirate`, @`po_ref_no`, @`inv_date`, @`reporting_month`, @`line_count`, @`total_qty_mt`, @`invoice_net_aed`, @`invoice_vat_aed`, @`invoice_gross_aed`)
SET
    `purchase_invoice_id` = NULLIF(@`purchase_invoice_id`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `supplier_inv_no` = NULLIF(@`supplier_inv_no`, ''),
    `supplier_emirate` = NULLIF(@`supplier_emirate`, ''),
    `po_ref_no` = NULLIF(@`po_ref_no`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `line_count` = NULLIF(@`line_count`, ''),
    `total_qty_mt` = NULLIF(@`total_qty_mt`, ''),
    `invoice_net_aed` = NULLIF(@`invoice_net_aed`, ''),
    `invoice_vat_aed` = NULLIF(@`invoice_vat_aed`, ''),
    `invoice_gross_aed` = NULLIF(@`invoice_gross_aed`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/purchase_lines.csv'
INTO TABLE `purchase_lines`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`purchase_line_id`, @`purchase_invoice_id`, @`source_excel_row`, @`supplier_party_id`, @`supplier_emirate`, @`po_ref_no`, @`supplier_inv_no`, @`inv_date`, @`reporting_month`, @`item_description`, @`product_category`, @`steel_grade`, @`qty_pcs`, @`qty_mt`, @`unit_price_raw_aed`, @`pricing_basis`, @`effective_price_per_mt_aed`, @`net_amount_aed`, @`vat_amount_aed`, @`gross_amount_aed`, @`vat_rate_pct`, @`is_line_item_detail`, @`cleaning_note`)
SET
    `purchase_line_id` = NULLIF(@`purchase_line_id`, ''),
    `purchase_invoice_id` = NULLIF(@`purchase_invoice_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `supplier_emirate` = NULLIF(@`supplier_emirate`, ''),
    `po_ref_no` = NULLIF(@`po_ref_no`, ''),
    `supplier_inv_no` = NULLIF(@`supplier_inv_no`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `item_description` = NULLIF(@`item_description`, ''),
    `product_category` = NULLIF(@`product_category`, ''),
    `steel_grade` = NULLIF(@`steel_grade`, ''),
    `qty_pcs` = NULLIF(@`qty_pcs`, ''),
    `qty_mt` = NULLIF(@`qty_mt`, ''),
    `unit_price_raw_aed` = NULLIF(@`unit_price_raw_aed`, ''),
    `pricing_basis` = NULLIF(@`pricing_basis`, ''),
    `effective_price_per_mt_aed` = NULLIF(@`effective_price_per_mt_aed`, ''),
    `net_amount_aed` = NULLIF(@`net_amount_aed`, ''),
    `vat_amount_aed` = NULLIF(@`vat_amount_aed`, ''),
    `gross_amount_aed` = NULLIF(@`gross_amount_aed`, ''),
    `vat_rate_pct` = NULLIF(@`vat_rate_pct`, ''),
    `is_line_item_detail` = NULLIF(@`is_line_item_detail`, ''),
    `cleaning_note` = NULLIF(@`cleaning_note`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/purchase_credit_notes.csv'
INTO TABLE `purchase_credit_notes`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`purchase_cn_line_id`, @`purchase_invoice_id`, @`source_excel_row`, @`supplier_party_id`, @`supplier_emirate`, @`credit_note_no`, @`raw_inv_ref`, @`linked_supplier_inv_no`, @`cn_date`, @`reporting_month`, @`item_description`, @`product_category`, @`steel_grade`, @`qty_pcs`, @`qty_mt`, @`unit_price_per_mt_aed`, @`net_credit_aed`, @`vat_credit_aed`, @`gross_credit_aed`)
SET
    `purchase_cn_line_id` = NULLIF(@`purchase_cn_line_id`, ''),
    `purchase_invoice_id` = NULLIF(@`purchase_invoice_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `supplier_emirate` = NULLIF(@`supplier_emirate`, ''),
    `credit_note_no` = NULLIF(@`credit_note_no`, ''),
    `raw_inv_ref` = NULLIF(@`raw_inv_ref`, ''),
    `linked_supplier_inv_no` = NULLIF(@`linked_supplier_inv_no`, ''),
    `cn_date` = NULLIF(@`cn_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `item_description` = NULLIF(@`item_description`, ''),
    `product_category` = NULLIF(@`product_category`, ''),
    `steel_grade` = NULLIF(@`steel_grade`, ''),
    `qty_pcs` = NULLIF(@`qty_pcs`, ''),
    `qty_mt` = NULLIF(@`qty_mt`, ''),
    `unit_price_per_mt_aed` = NULLIF(@`unit_price_per_mt_aed`, ''),
    `net_credit_aed` = NULLIF(@`net_credit_aed`, ''),
    `vat_credit_aed` = NULLIF(@`vat_credit_aed`, ''),
    `gross_credit_aed` = NULLIF(@`gross_credit_aed`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/domestic_sales_documents.csv'
INTO TABLE `domestic_sales_documents`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`document_no`, @`document_type`, @`customer_party_id`, @`customer_emirate`, @`inv_date`, @`reporting_month`, @`line_count`, @`total_qty_mt_clean`, @`doc_net_aed`, @`doc_vat_aed`, @`doc_gross_aed`, @`has_suspected_duplicate_key`)
SET
    `document_no` = NULLIF(@`document_no`, ''),
    `document_type` = NULLIF(@`document_type`, ''),
    `customer_party_id` = NULLIF(@`customer_party_id`, ''),
    `customer_emirate` = NULLIF(@`customer_emirate`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `line_count` = NULLIF(@`line_count`, ''),
    `total_qty_mt_clean` = NULLIF(@`total_qty_mt_clean`, ''),
    `doc_net_aed` = NULLIF(@`doc_net_aed`, ''),
    `doc_vat_aed` = NULLIF(@`doc_vat_aed`, ''),
    `doc_gross_aed` = NULLIF(@`doc_gross_aed`, ''),
    `has_suspected_duplicate_key` = NULLIF(@`has_suspected_duplicate_key`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/domestic_sales_lines.csv'
INTO TABLE `domestic_sales_lines`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`sales_line_id`, @`source_excel_row`, @`document_no`, @`document_type`, @`customer_party_id`, @`customer_emirate`, @`inv_date`, @`reporting_month`, @`item_description`, @`product_category`, @`steel_grade`, @`qty_pcs`, @`qty_mt_raw`, @`qty_mt_clean`, @`unit_price_raw_aed`, @`pricing_basis`, @`effective_price_per_mt_aed`, @`net_amount_aed`, @`vat_amount_aed`, @`gross_amount_aed`, @`deal_batch_tag`, @`is_suspected_duplicate_key`, @`anomaly_flag`)
SET
    `sales_line_id` = NULLIF(@`sales_line_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `document_no` = NULLIF(@`document_no`, ''),
    `document_type` = NULLIF(@`document_type`, ''),
    `customer_party_id` = NULLIF(@`customer_party_id`, ''),
    `customer_emirate` = NULLIF(@`customer_emirate`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `item_description` = NULLIF(@`item_description`, ''),
    `product_category` = NULLIF(@`product_category`, ''),
    `steel_grade` = NULLIF(@`steel_grade`, ''),
    `qty_pcs` = NULLIF(@`qty_pcs`, ''),
    `qty_mt_raw` = NULLIF(@`qty_mt_raw`, ''),
    `qty_mt_clean` = NULLIF(@`qty_mt_clean`, ''),
    `unit_price_raw_aed` = NULLIF(@`unit_price_raw_aed`, ''),
    `pricing_basis` = NULLIF(@`pricing_basis`, ''),
    `effective_price_per_mt_aed` = NULLIF(@`effective_price_per_mt_aed`, ''),
    `net_amount_aed` = NULLIF(@`net_amount_aed`, ''),
    `vat_amount_aed` = NULLIF(@`vat_amount_aed`, ''),
    `gross_amount_aed` = NULLIF(@`gross_amount_aed`, ''),
    `deal_batch_tag` = NULLIF(@`deal_batch_tag`, ''),
    `is_suspected_duplicate_key` = NULLIF(@`is_suspected_duplicate_key`, ''),
    `anomaly_flag` = NULLIF(@`anomaly_flag`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/voided_sales_invoices.csv'
INTO TABLE `voided_sales_invoices`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`sales_inv_no`, @`void_id`, @`source_excel_row`, @`recorded_month`, @`status`)
SET
    `sales_inv_no` = NULLIF(@`sales_inv_no`, ''),
    `void_id` = NULLIF(@`void_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `recorded_month` = NULLIF(@`recorded_month`, ''),
    `status` = NULLIF(@`status`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/sales_credit_notes.csv'
INTO TABLE `sales_credit_notes`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`sales_cn_line_id`, @`source_excel_row`, @`credit_note_no`, @`linked_sales_inv_no`, @`customer_party_id`, @`customer_emirate`, @`cn_date`, @`reporting_month`, @`item_description`, @`product_category`, @`steel_grade`, @`qty_pcs`, @`unit_price_per_pcs_aed`, @`net_credit_aed`, @`vat_credit_aed`, @`gross_credit_aed`)
SET
    `sales_cn_line_id` = NULLIF(@`sales_cn_line_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `credit_note_no` = NULLIF(@`credit_note_no`, ''),
    `linked_sales_inv_no` = NULLIF(@`linked_sales_inv_no`, ''),
    `customer_party_id` = NULLIF(@`customer_party_id`, ''),
    `customer_emirate` = NULLIF(@`customer_emirate`, ''),
    `cn_date` = NULLIF(@`cn_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `item_description` = NULLIF(@`item_description`, ''),
    `product_category` = NULLIF(@`product_category`, ''),
    `steel_grade` = NULLIF(@`steel_grade`, ''),
    `qty_pcs` = NULLIF(@`qty_pcs`, ''),
    `unit_price_per_pcs_aed` = NULLIF(@`unit_price_per_pcs_aed`, ''),
    `net_credit_aed` = NULLIF(@`net_credit_aed`, ''),
    `vat_credit_aed` = NULLIF(@`vat_credit_aed`, ''),
    `gross_credit_aed` = NULLIF(@`gross_credit_aed`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/export_invoices.csv'
INTO TABLE `export_invoices`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`export_inv_no`, @`customer_party_id`, @`destination_country`, @`destination_city`, @`customer_tax_token`, @`inv_date`, @`reporting_month`, @`line_count`, @`total_qty_pcs`, @`total_qty_mt_clean`, @`invoice_net_aed`)
SET
    `export_inv_no` = NULLIF(@`export_inv_no`, ''),
    `customer_party_id` = NULLIF(@`customer_party_id`, ''),
    `destination_country` = NULLIF(@`destination_country`, ''),
    `destination_city` = NULLIF(@`destination_city`, ''),
    `customer_tax_token` = NULLIF(@`customer_tax_token`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `line_count` = NULLIF(@`line_count`, ''),
    `total_qty_pcs` = NULLIF(@`total_qty_pcs`, ''),
    `total_qty_mt_clean` = NULLIF(@`total_qty_mt_clean`, ''),
    `invoice_net_aed` = NULLIF(@`invoice_net_aed`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/export_lines.csv'
INTO TABLE `export_lines`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`export_line_id`, @`source_excel_row`, @`export_inv_no`, @`customer_party_id`, @`destination_country`, @`destination_city`, @`customer_tax_token`, @`inv_date`, @`reporting_month`, @`item_description`, @`product_category`, @`steel_grade`, @`qty_pcs`, @`qty_mt_raw`, @`qty_mt_clean`, @`effective_price_per_mt_aed`, @`net_amount_aed`, @`vat_amount_aed`, @`gross_amount_aed`, @`anomaly_flag`)
SET
    `export_line_id` = NULLIF(@`export_line_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `export_inv_no` = NULLIF(@`export_inv_no`, ''),
    `customer_party_id` = NULLIF(@`customer_party_id`, ''),
    `destination_country` = NULLIF(@`destination_country`, ''),
    `destination_city` = NULLIF(@`destination_city`, ''),
    `customer_tax_token` = NULLIF(@`customer_tax_token`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `item_description` = NULLIF(@`item_description`, ''),
    `product_category` = NULLIF(@`product_category`, ''),
    `steel_grade` = NULLIF(@`steel_grade`, ''),
    `qty_pcs` = NULLIF(@`qty_pcs`, ''),
    `qty_mt_raw` = NULLIF(@`qty_mt_raw`, ''),
    `qty_mt_clean` = NULLIF(@`qty_mt_clean`, ''),
    `effective_price_per_mt_aed` = NULLIF(@`effective_price_per_mt_aed`, ''),
    `net_amount_aed` = NULLIF(@`net_amount_aed`, ''),
    `vat_amount_aed` = NULLIF(@`vat_amount_aed`, ''),
    `gross_amount_aed` = NULLIF(@`gross_amount_aed`, ''),
    `anomaly_flag` = NULLIF(@`anomaly_flag`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/import_contracts.csv'
INTO TABLE `import_contracts`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`contract_key`, @`supplier_party_id`, @`origin_country`, @`contract_date`, @`primary_item_family`, @`shipment_count`, @`total_qty_mt`, @`contract_value_usd`, @`contract_value_aed_peg`)
SET
    `contract_key` = NULLIF(@`contract_key`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `origin_country` = NULLIF(@`origin_country`, ''),
    `contract_date` = NULLIF(@`contract_date`, ''),
    `primary_item_family` = NULLIF(@`primary_item_family`, ''),
    `shipment_count` = NULLIF(@`shipment_count`, ''),
    `total_qty_mt` = NULLIF(@`total_qty_mt`, ''),
    `contract_value_usd` = NULLIF(@`contract_value_usd`, ''),
    `contract_value_aed_peg` = NULLIF(@`contract_value_aed_peg`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/import_shipments.csv'
INTO TABLE `import_shipments`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`import_shipment_id`, @`source_excel_row`, @`contract_key`, @`contract_date`, @`supplier_party_id`, @`origin_country`, @`mill_inv_no`, @`inv_date`, @`reporting_month`, @`item_description`, @`product_category`, @`qty_mt`, @`unit_price_per_mt_usd`, @`inv_value_usd`, @`inv_value_aed_peg`, @`cargo_status`, @`received_date`, @`stock_disposition_tag`, @`cleaning_note`)
SET
    `import_shipment_id` = NULLIF(@`import_shipment_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `contract_key` = NULLIF(@`contract_key`, ''),
    `contract_date` = NULLIF(@`contract_date`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `origin_country` = NULLIF(@`origin_country`, ''),
    `mill_inv_no` = NULLIF(@`mill_inv_no`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `item_description` = NULLIF(@`item_description`, ''),
    `product_category` = NULLIF(@`product_category`, ''),
    `qty_mt` = NULLIF(@`qty_mt`, ''),
    `unit_price_per_mt_usd` = NULLIF(@`unit_price_per_mt_usd`, ''),
    `inv_value_usd` = NULLIF(@`inv_value_usd`, ''),
    `inv_value_aed_peg` = NULLIF(@`inv_value_aed_peg`, ''),
    `cargo_status` = NULLIF(@`cargo_status`, ''),
    `received_date` = NULLIF(@`received_date`, ''),
    `stock_disposition_tag` = NULLIF(@`stock_disposition_tag`, ''),
    `cleaning_note` = NULLIF(@`cleaning_note`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/import_payments.csv'
INTO TABLE `import_payments`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`import_payment_id`, @`source_excel_row`, @`contract_key`, @`supplier_party_id`, @`payment_date`, @`reporting_month`, @`payment_type`, @`payment_usd`, @`payment_aed_peg`)
SET
    `import_payment_id` = NULLIF(@`import_payment_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `contract_key` = NULLIF(@`contract_key`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `payment_date` = NULLIF(@`payment_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `payment_type` = NULLIF(@`payment_type`, ''),
    `payment_usd` = NULLIF(@`payment_usd`, ''),
    `payment_aed_peg` = NULLIF(@`payment_aed_peg`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/service_invoices.csv'
INTO TABLE `service_invoices`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`service_invoice_id`, @`vendor_party_id`, @`service_inv_no`, @`vendor_emirate`, @`inv_date`, @`reporting_month`, @`line_count`, @`invoice_raw_net_aed`, @`invoice_opex_net_aed`, @`invoice_passthrough_base_aed`, @`invoice_capex_net_aed`, @`invoice_vat_aed`, @`invoice_raw_gross_aed`)
SET
    `service_invoice_id` = NULLIF(@`service_invoice_id`, ''),
    `vendor_party_id` = NULLIF(@`vendor_party_id`, ''),
    `service_inv_no` = NULLIF(@`service_inv_no`, ''),
    `vendor_emirate` = NULLIF(@`vendor_emirate`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `line_count` = NULLIF(@`line_count`, ''),
    `invoice_raw_net_aed` = NULLIF(@`invoice_raw_net_aed`, ''),
    `invoice_opex_net_aed` = NULLIF(@`invoice_opex_net_aed`, ''),
    `invoice_passthrough_base_aed` = NULLIF(@`invoice_passthrough_base_aed`, ''),
    `invoice_capex_net_aed` = NULLIF(@`invoice_capex_net_aed`, ''),
    `invoice_vat_aed` = NULLIF(@`invoice_vat_aed`, ''),
    `invoice_raw_gross_aed` = NULLIF(@`invoice_raw_gross_aed`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/service_lines.csv'
INTO TABLE `service_lines`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`service_line_id`, @`service_invoice_id`, @`source_excel_row`, @`vendor_party_id`, @`vendor_emirate`, @`service_inv_no`, @`inv_date`, @`reporting_month`, @`linked_doc_ref`, @`service_category`, @`accounting_treatment`, @`raw_net_amount_aed`, @`opex_net_aed`, @`passthrough_cargo_base_aed`, @`capex_net_aed`, @`vat_amount_aed`, @`raw_gross_amount_aed`, @`cleaning_note`)
SET
    `service_line_id` = NULLIF(@`service_line_id`, ''),
    `service_invoice_id` = NULLIF(@`service_invoice_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `vendor_party_id` = NULLIF(@`vendor_party_id`, ''),
    `vendor_emirate` = NULLIF(@`vendor_emirate`, ''),
    `service_inv_no` = NULLIF(@`service_inv_no`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `linked_doc_ref` = NULLIF(@`linked_doc_ref`, ''),
    `service_category` = NULLIF(@`service_category`, ''),
    `accounting_treatment` = NULLIF(@`accounting_treatment`, ''),
    `raw_net_amount_aed` = NULLIF(@`raw_net_amount_aed`, ''),
    `opex_net_aed` = NULLIF(@`opex_net_aed`, ''),
    `passthrough_cargo_base_aed` = NULLIF(@`passthrough_cargo_base_aed`, ''),
    `capex_net_aed` = NULLIF(@`capex_net_aed`, ''),
    `vat_amount_aed` = NULLIF(@`vat_amount_aed`, ''),
    `raw_gross_amount_aed` = NULLIF(@`raw_gross_amount_aed`, ''),
    `cleaning_note` = NULLIF(@`cleaning_note`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/operating_expenses.csv'
INTO TABLE `operating_expenses`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`expense_id`, @`source_sr_no`, @`source_excel_row`, @`expense_category`, @`payee_anonymized_id`, @`vendor_party_id`, @`voucher_no`, @`expense_date`, @`reporting_month`, @`payment_date`, @`payment_method`, @`payment_status`, @`amount_aed`, @`is_suspected_duplicate_key`, @`cleaning_note`)
SET
    `expense_id` = NULLIF(@`expense_id`, ''),
    `source_sr_no` = NULLIF(@`source_sr_no`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `expense_category` = NULLIF(@`expense_category`, ''),
    `payee_anonymized_id` = NULLIF(@`payee_anonymized_id`, ''),
    `vendor_party_id` = NULLIF(@`vendor_party_id`, ''),
    `voucher_no` = NULLIF(@`voucher_no`, ''),
    `expense_date` = NULLIF(@`expense_date`, ''),
    `reporting_month` = NULLIF(@`reporting_month`, ''),
    `payment_date` = NULLIF(@`payment_date`, ''),
    `payment_method` = NULLIF(@`payment_method`, ''),
    `payment_status` = NULLIF(@`payment_status`, ''),
    `amount_aed` = NULLIF(@`amount_aed`, ''),
    `is_suspected_duplicate_key` = NULLIF(@`is_suspected_duplicate_key`, ''),
    `cleaning_note` = NULLIF(@`cleaning_note`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/receivables_2025.csv'
INTO TABLE `receivables_2025`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`ar_line_id`, @`source_excel_row`, @`customer_party_id`, @`sales_inv_no`, @`inv_date`, @`payment_terms_days`, @`due_date`, @`billed_gross_tranche_aed`, @`received_posted_aed`, @`receipt_date`, @`cheque_token`, @`raw_status_flag`, @`reconciled_collection_status`, @`source_stock_tag`, @`invoice_outstanding_posted_aed`, @`cleaning_note`)
SET
    `ar_line_id` = NULLIF(@`ar_line_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `customer_party_id` = NULLIF(@`customer_party_id`, ''),
    `sales_inv_no` = NULLIF(@`sales_inv_no`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `payment_terms_days` = NULLIF(@`payment_terms_days`, ''),
    `due_date` = NULLIF(@`due_date`, ''),
    `billed_gross_tranche_aed` = NULLIF(@`billed_gross_tranche_aed`, ''),
    `received_posted_aed` = NULLIF(@`received_posted_aed`, ''),
    `receipt_date` = NULLIF(@`receipt_date`, ''),
    `cheque_token` = NULLIF(@`cheque_token`, ''),
    `raw_status_flag` = NULLIF(@`raw_status_flag`, ''),
    `reconciled_collection_status` = NULLIF(@`reconciled_collection_status`, ''),
    `source_stock_tag` = NULLIF(@`source_stock_tag`, ''),
    `invoice_outstanding_posted_aed` = NULLIF(@`invoice_outstanding_posted_aed`, ''),
    `cleaning_note` = NULLIF(@`cleaning_note`, '');

LOAD DATA LOCAL INFILE 'data/processed/sql_tables/payables_2025.csv'
INTO TABLE `payables_2025`
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@`ap_line_id`, @`source_excel_row`, @`source_ledger`, @`supplier_party_id`, @`supplier_inv_no`, @`linked_purchase_invoice_id`, @`linked_service_invoice_id`, @`inv_date`, @`pdc_credit_days`, @`due_date`, @`billed_net_of_cn_aed`, @`paid_posted_aed`, @`paid_reconciled_aed`, @`payment_method`, @`cheque_token`, @`cheque_date`, @`raw_status_flag`, @`deal_allocation_tag`, @`invoice_balance_reconciled_aed`, @`reconciled_payment_status`, @`cleaning_note`)
SET
    `ap_line_id` = NULLIF(@`ap_line_id`, ''),
    `source_excel_row` = NULLIF(@`source_excel_row`, ''),
    `source_ledger` = NULLIF(@`source_ledger`, ''),
    `supplier_party_id` = NULLIF(@`supplier_party_id`, ''),
    `supplier_inv_no` = NULLIF(@`supplier_inv_no`, ''),
    `linked_purchase_invoice_id` = NULLIF(@`linked_purchase_invoice_id`, ''),
    `linked_service_invoice_id` = NULLIF(@`linked_service_invoice_id`, ''),
    `inv_date` = NULLIF(@`inv_date`, ''),
    `pdc_credit_days` = NULLIF(@`pdc_credit_days`, ''),
    `due_date` = NULLIF(@`due_date`, ''),
    `billed_net_of_cn_aed` = NULLIF(@`billed_net_of_cn_aed`, ''),
    `paid_posted_aed` = NULLIF(@`paid_posted_aed`, ''),
    `paid_reconciled_aed` = NULLIF(@`paid_reconciled_aed`, ''),
    `payment_method` = NULLIF(@`payment_method`, ''),
    `cheque_token` = NULLIF(@`cheque_token`, ''),
    `cheque_date` = NULLIF(@`cheque_date`, ''),
    `raw_status_flag` = NULLIF(@`raw_status_flag`, ''),
    `deal_allocation_tag` = NULLIF(@`deal_allocation_tag`, ''),
    `invoice_balance_reconciled_aed` = NULLIF(@`invoice_balance_reconciled_aed`, ''),
    `reconciled_payment_status` = NULLIF(@`reconciled_payment_status`, ''),
    `cleaning_note` = NULLIF(@`cleaning_note`, '');
