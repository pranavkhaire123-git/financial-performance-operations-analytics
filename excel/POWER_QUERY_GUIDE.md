# Advanced Excel and Power Query workflow

The generated financial_operations_report.xlsx contains an Executive Summary and filterable Excel Tables for Retail Monthly, Product Velocity, Supplier Payments, SEC Annual Facts and SEC Financial Summary. The Python generator does not embed native PivotTable caches; create PivotTables from the tables in Excel.

## Power Query
1. Data → Get Data → From Text/CSV for each output CSV or From Workbook for the generated report.
2. Promote headers; trim/clean text keys; set invoice dates to Date/DateTime and financial values to Decimal Number.
3. Keep invoice_no, stock_code, supplier and XBRL tag fields as Text.
4. Add a Payment Delay Band only when days_after_due exists: 1–7, 8–30, 31–60, 61+. Do not classify missing dates as on-time.
5. Load each query to its own table. Do not merge the three datasets into one company model.

## Suggested PivotTables
- SEC Financial Summary: Rows fiscal_year; Values revenue, cost_of_revenue, operating_income, operating_cash_flow, inventory, gross_margin_pct.
- Supplier Payments: Rows supplier; Values count of invoice_reference, sum of invoice_amount, average days_after_due; filter is_late.
- Retail Monthly: Rows month; Values net_sales_gbp, units_sold, invoices.
- Product Velocity: Rows stock_code/description; Values units_sold, revenue_gbp, units_per_active_day; Top 10 filter.

Useful formulas:
- Gross margin: =IFERROR([@[gross_profit]]/[@revenue],0)
- Days after due: =[@[payment_date]]-[@[due_date]]
- SKU velocity: =IFERROR([@[units_sold]]/[@[active_days]],0)
