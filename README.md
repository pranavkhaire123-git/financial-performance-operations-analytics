# Financial Performance & Operations Intelligence System

An end-to-end Data Analyst portfolio project using Python (Pandas, NumPy), PostgreSQL, Excel/Power Query and Power BI-ready outputs to examine profitability, operating costs, cash generation, supplier payment delays and retail product movement.

**Data integrity:** three independent public sources are deliberately kept separate. Barnet's published source is a late-payment extract, not a complete invoice population. UCI Online Retail contains transactions but no stock-on-hand, purchase orders or SKU cost. Do not infer all-invoice late rates or stockout/reorder quantities from these datasets.

## Sources and scope

| Domain | Source | Metrics | Limitations |
|---|---|---|---|
| Corporate financials | SEC Companyfacts, Walmart Inc. (CIK 104169) | Revenue, cost of revenue, SG&A, operating/net income, operating cash flow, capex, inventory where reported | SEC tags and fiscal periods vary; raw tag/form/filed provenance retained |
| Supplier payments | London Borough of Barnet Open Data, Financial Invoices Late Payments | Invoice amount, due/cleared dates, days after due, supplier concentration | Late-payment-only publication; cannot calculate an all-invoice late rate |
| Retail operations | UCI Online Retail (Chen, 2015), CC BY 4.0 | Sales, units, SKU velocity, monthly trend, cancellations/negative quantity | No stock-on-hand, purchases or unit cost; sales velocity is a movement proxy |

Attribution: Chen (2015), UCI Online Retail, DOI 10.24432/C5BW33; London Borough of Barnet Open Data, Open Government Licence; SEC EDGAR Companyfacts API. Sources: [SEC](https://www.sec.gov/edgar/sec-api-documentation) · [Barnet](https://open.barnet.gov.uk/dataset/financial-invoices-late-payments-2g58n) · [UCI](https://archive.ics.uci.edu/dataset/352/online+retail).

## Architecture

Public SEC JSON + Barnet XLSX + UCI ZIP → data/raw/ → Python ingestion/cleaning/KPIs → data/processed/ and outputs/ (CSV, JSON, PNG, Excel) → PostgreSQL queries and Power BI model. Source domains are not joined as a fictitious company ledger.

## Run locally

Python 3.10+ and internet access required for first data acquisition.

    git clone https://github.com/pranavkhaire123-git/financial-performance-operations-analytics.git
    cd financial-performance-operations-analytics
    python -m venv .venv
    python -m pip install -r requirements.txt

Set a real SEC contact string (SEC fair-access guidance):
    # PowerShell
    $env:SEC_USER_AGENT="Your Name your.email@example.com"
    # macOS/Linux
    export SEC_USER_AGENT="Your Name your.email@example.com"

Run: python run_pipeline.py

Raw downloads are local and git-ignored. Outputs include retail_monthly_kpis.csv, product_velocity.csv, supplier_payment_analysis.csv, sec_annual_financial_facts.csv, sec_annual_financial_summary.csv, business_recommendations.csv, kpi_summary.json, charts and financial_operations_report.xlsx.

## PostgreSQL and Excel

Execute sql/01_schema.sql, load generated CSVs with example COPY statements, then run sql/02_analysis_queries.sql. The Excel workbook contains filterable tables designed for PivotTables/PivotCharts; native PivotTables can be created in Excel using excel/POWER_QUERY_GUIDE.md.

## Power BI

Use power_bi/measures.dax, theme.json, power_query_transformations.pq and POWER_BI_GUIDE.md. This repo supplies Power BI-ready data and build specifications; a native PBIX must be created and validated in Power BI Desktop and is not falsely represented as included.

## Validation

Run pytest -q. Tests use deterministic in-memory fixtures and validate transformation logic. A full live-source integration run requires internet access and an SEC user-agent contact. See docs/PROJECT_CHECKLIST.md.

## Definitions and guardrails

Gross profit = revenue − cost of revenue; margins use reported SEC facts; inventory turnover = cost of revenue / average inventory; DIO = 365 / turnover; days after due = payment date − due date. Ratios remain null if inputs are unavailable. Retail sales exclude cancellation/negative quantity rows from positive sales while preserving them for returns analysis. Currency is not combined across sources (retail GBP, SEC facts typically USD, Barnet source GBP).

See docs/METHODOLOGY.md, DATA_DICTIONARY.md, DATA_PROVENANCE.md and ANALYSIS_PLAN.md for full documentation.
