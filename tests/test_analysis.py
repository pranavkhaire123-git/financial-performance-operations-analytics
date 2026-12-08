import pandas as pd
from financial_ops.cleaning import clean_retail, clean_supplier_invoices
from financial_ops.analysis import retail_kpis, invoice_payment_kpis, sec_fact_frame


def test_retail_cleaning_and_kpis():
    raw = pd.DataFrame({"InvoiceNo":["1001","C1002","1003"],"StockCode":["A","A","B"],
        "Description":["Item A","Item A","Item B"],"Quantity":[2,-1,3],
        "InvoiceDate":["2011-01-01","2011-01-02","2011-01-03"],"UnitPrice":[5,5,0]})
    clean = clean_retail(raw)
    kpi = retail_kpis(clean)
    assert len(clean) == 3
    assert kpi["positive_sales_value_gbp"] == 10
    assert kpi["units_sold"] == 2
    assert kpi["return_or_cancellation_rows"] == 1


def test_supplier_payment_days_late():
    raw = pd.DataFrame({"Supplier Name":["A","B"],"Invoice Date":["2024-01-01","2024-01-01"],
        "Due Date":["2024-01-10","2024-01-10"],"Payment Date":["2024-01-12","2024-01-08"],"Gross Value":["£100.00",200]})
    clean = clean_supplier_invoices(raw)
    result = invoice_payment_kpis(clean)
    assert clean.loc[0, "invoice_amount"] == 100
    assert result["late_invoice_count"] == 1
    assert result["late_invoice_rate_pct_within_published_subset"] == 50
    assert result["late_invoice_amount"] == 100


def test_sec_fact_extraction_keeps_fiscal_year():
    data = {"facts":{"us-gaap":{"Revenues":{"units":{"USD":[
        {"form":"10-K","fp":"FY","fy":2023,"end":"2023-12-31","val":1000,"filed":"2024-02-01"},
        {"form":"10-Q","fp":"Q1","fy":2024,"end":"2024-03-31","val":200,"filed":"2024-05-01"}]}}}}}
    out = sec_fact_frame(data, {"revenue":["Revenues"]})
    assert len(out) == 1
    assert out.iloc[0]["value"] == 1000
