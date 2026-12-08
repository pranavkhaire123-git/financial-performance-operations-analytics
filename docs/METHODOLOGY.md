# Methodology

1. Acquire the official UCI ZIP, Barnet published XLSX and SEC Companyfacts JSON. Raw downloads remain local and are excluded from Git.
2. Standardize headers; parse dates/numerics; drop exact duplicates; preserve cancellation/negative quantity records; do not impute missing financial facts.
3. Derive retail sales/SKU movement, days after due, reported financial ratios and inventory turnover only when required inputs exist.
4. Preserve SEC XBRL tag, unit, form, period end and filing date. Keep the three source domains separate.
5. Export CSVs, JSON KPI summary, PNG charts and an Excel workbook with filterable tables. SQL and Power BI files consume the same outputs.
6. Validate with deterministic unit tests; full integration requires internet access to source systems and an SEC user-agent contact.

## Financial definitions
- Gross profit = revenue − cost of revenue.
- Gross margin = gross profit / revenue.
- Operating margin = operating income / revenue.
- Net margin = net income / revenue.
- Free cash flow proxy = operating cash flow − capital expenditure; this is not a company-defined non-GAAP metric.
- Inventory turnover = cost of revenue / average beginning and ending inventory.
- Days inventory outstanding = 365 / inventory turnover.
- Days after due = payment/cleared date − due date.
- Retail net sales = positive quantity × positive unit price on sale rows; cancellation/negative quantity rows remain separately available.

Ratios are null when inputs are missing or denominator is zero. No missing financial metric is fabricated.
