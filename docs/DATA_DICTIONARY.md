# Data dictionary

## Retail transactions
- invoice_no: source invoice identifier; values beginning with C indicate cancellations.
- stock_code, description: product key and source description.
- quantity, unit_price: source quantity and unit price (GBP).
- invoice_date: source transaction timestamp.
- line_revenue_gbp: quantity × unit price; negative values are retained.
- transaction_type: sale, cancellation, negative_quantity or non_positive_price.
- net_sales_gbp: positive sales only; cancellation/return rows do not inflate sales.
- month: calendar month derived from invoice timestamp.

## Supplier payments
- supplier, invoice_reference: source supplier and invoice fields where present.
- invoice_date, due_date, payment_date: parsed source dates.
- invoice_amount: source gross invoice amount.
- days_after_due: payment date minus due date; positive = paid late, zero = on due date, negative = early.
- is_late: true when days_after_due > 0.

## SEC facts
- metric: standardized concept label used by this project.
- tag: exact SEC us-gaap tag selected.
- unit, fiscal_year, period_end, value, form, filed, frame: source fact and provenance fields.

## Important non-fields
The sources do not contain a shared entity key, a complete invoice population, retail inventory on hand, purchase orders or per-SKU costs. These values are not fabricated or imputed.
