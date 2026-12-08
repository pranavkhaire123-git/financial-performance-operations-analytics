CREATE SCHEMA IF NOT EXISTS finance_ops;

-- The three public sources are independent domains, not one joined ledger.
CREATE TABLE IF NOT EXISTS finance_ops.retail_transactions (
 invoice_no TEXT, stock_code TEXT, description TEXT, quantity NUMERIC,
 invoice_date TIMESTAMP, unit_price NUMERIC(14,4), customer_id TEXT, country TEXT,
 is_cancellation BOOLEAN, line_revenue_gbp NUMERIC(16,2), transaction_type TEXT,
 net_sales_gbp NUMERIC(16,2), month TEXT
);
CREATE TABLE IF NOT EXISTS finance_ops.supplier_invoice_payments (
 supplier TEXT, invoice_reference TEXT, invoice_date DATE, due_date DATE,
 payment_date DATE, invoice_amount NUMERIC(16,2), days_after_due INTEGER, is_late BOOLEAN
);
CREATE TABLE IF NOT EXISTS finance_ops.sec_annual_financial_facts (
 metric TEXT, tag TEXT, unit TEXT, fiscal_year INTEGER, period_end DATE,
 value NUMERIC(24,2), form TEXT, filed DATE, frame TEXT
);
CREATE INDEX IF NOT EXISTS ix_retail_date ON finance_ops.retail_transactions(invoice_date);
CREATE INDEX IF NOT EXISTS ix_retail_stock ON finance_ops.retail_transactions(stock_code);
CREATE INDEX IF NOT EXISTS ix_supplier_due ON finance_ops.supplier_invoice_payments(due_date);
CREATE INDEX IF NOT EXISTS ix_sec_metric_year ON finance_ops.sec_annual_financial_facts(metric, fiscal_year);

-- Load with psql \copy from the repository root after pipeline run:
-- \copy finance_ops.retail_transactions FROM 'data/processed/retail_transactions_clean.csv' CSV HEADER;
-- \copy finance_ops.supplier_invoice_payments FROM 'data/processed/supplier_invoice_payments_clean.csv' CSV HEADER;
-- \copy finance_ops.sec_annual_financial_facts FROM 'outputs/sec_annual_financial_facts.csv' CSV HEADER;
