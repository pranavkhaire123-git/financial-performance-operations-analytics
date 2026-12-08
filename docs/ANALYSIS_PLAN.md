# Analysis plan

## Financial performance (SEC Companyfacts)
- Reconcile revenue, cost of revenue, SG&A, operating income and net income by fiscal year.
- Calculate gross, operating and net margins only when numerator and denominator are available.
- Compare operating cash flow with net income; inspect capital expenditure and CFO-minus-capex proxy when both values exist.
- Calculate inventory turnover as cost of revenue / average inventory and DIO as 365 / turnover. First year may lack beginning inventory and should remain blank.

## Supplier payment performance (Barnet Open Data)
- Calculate days after due date from cleared/payment date minus due date.
- Rank published late-payment records by supplier, gross value and delay severity.
- Assess concentration within the published extract.
- Do not calculate a late-payment rate for all invoices because on-time invoices are not in the extract.

## Retail operations (UCI Online Retail)
- Exclude cancellation/negative-quantity rows from positive sales KPIs while preserving them for returns analysis.
- Trend monthly sales and units; rank SKU velocity and revenue.
- Use units per active selling day as a demand movement indicator.
- Do not label sales velocity as stock turnover or calculate stockout/reorder recommendations without stock-on-hand and replenishment data.

## Recommendation rules
Recommend supplier review only when supplier-level delay/value evidence is material; margin review only after validating reported tags and fiscal-period consistency; assortment review based on observed demand concentration. Replenishment quantity requires lead time, safety stock and on-hand data. State evidence, limitation and next data needed for each recommendation.
