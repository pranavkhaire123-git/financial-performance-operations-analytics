# Power BI dashboard build guide

A native PBIX cannot be generated or validated outside Power BI Desktop. This project provides Power Query-ready CSVs, DAX measures, theme JSON and a report build specification.

## Load data
1. Run python run_pipeline.py after acquiring source files.
2. Load outputs/retail_monthly_kpis.csv, outputs/product_velocity.csv, outputs/supplier_payment_analysis.csv and outputs/sec_annual_financial_summary.csv.
3. Add measures from measures.dax to the matching tables.
4. Import theme.json from View → Themes → Browse for themes.
5. Keep the three source domains separate; do not join them as one company.

## Report pages
- Executive financials: revenue, gross profit/margin, operating income, operating cash flow, inventory turnover and DIO by fiscal year (SEC companyfacts).
- Supplier payment performance: published late-payment records, gross value and days-after-due by supplier. Label it as a late-payment extract; never show an all-invoice late rate.
- Retail operations: net sales GBP, units sold, SKU velocity, monthly trend, top products and cancellation/negative-quantity signals.

Set date fields to Date/DateTime, financial values to Decimal Number, IDs to Text, and disable automatic relationships across unrelated domains. Build separate date dimensions if required.
