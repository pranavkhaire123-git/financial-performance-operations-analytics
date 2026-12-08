// Power Query M example; replace the path with your local project path.
let
    Source = Csv.Document(File.Contents("C:\\PATH\\TO\\outputs\\sec_annual_financial_summary.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"fiscal_year", Int64.Type}, {"revenue", Currency.Type}, {"gross_profit", Currency.Type}, {"gross_margin_pct", Percentage.Type}, {"inventory_turnover_x", type number}})
in
    Typed

// Supplier payment: dates as Date, days_after_due as Whole Number.
// Retail: invoice_no and stock_code as Text; quantity as Whole Number.
