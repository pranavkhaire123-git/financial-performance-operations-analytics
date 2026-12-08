-- Monthly retail sales (GBP)
SELECT month, SUM(net_sales_gbp) AS net_sales_gbp,
       SUM(GREATEST(quantity, 0)) AS units_sold,
       COUNT(DISTINCT invoice_no) FILTER (WHERE transaction_type='sale') AS invoices
FROM finance_ops.retail_transactions GROUP BY month ORDER BY month;

-- Top SKU movement; not stock-on-hand.
SELECT stock_code, MAX(description) AS description,
       SUM(quantity) FILTER (WHERE transaction_type='sale' AND quantity>0) AS units_sold,
       SUM(net_sales_gbp) AS net_sales_gbp,
       COUNT(DISTINCT invoice_date::date) FILTER (WHERE transaction_type='sale') AS active_days
FROM finance_ops.retail_transactions
GROUP BY stock_code ORDER BY units_sold DESC NULLS LAST LIMIT 20;

-- Supplier exposure in a late-payment-only published extract.
SELECT supplier, COUNT(*) AS published_late_records,
       SUM(invoice_amount) AS gross_value,
       AVG(days_after_due) AS avg_days_after_due, MAX(days_after_due) AS max_days_after_due
FROM finance_ops.supplier_invoice_payments WHERE is_late=TRUE
GROUP BY supplier ORDER BY gross_value DESC;

-- SEC reported annual financials by metric.
WITH annual AS (
 SELECT fiscal_year,
   MAX(value) FILTER (WHERE metric='revenue') AS revenue,
   MAX(value) FILTER (WHERE metric='cost_of_revenue') AS cost_of_revenue,
   MAX(value) FILTER (WHERE metric='selling_general_admin') AS selling_general_admin,
   MAX(value) FILTER (WHERE metric='operating_income') AS operating_income,
   MAX(value) FILTER (WHERE metric='net_income') AS net_income,
   MAX(value) FILTER (WHERE metric='operating_cash_flow') AS operating_cash_flow,
   MAX(value) FILTER (WHERE metric='inventory') AS inventory
 FROM finance_ops.sec_annual_financial_facts GROUP BY fiscal_year
)
SELECT *, revenue-cost_of_revenue AS gross_profit,
       100.0*(revenue-cost_of_revenue)/NULLIF(revenue,0) AS gross_margin_pct,
       100.0*operating_income/NULLIF(revenue,0) AS operating_margin_pct
FROM annual ORDER BY fiscal_year;
