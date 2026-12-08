from __future__ import annotations
import pandas as pd
import numpy as np


def clean_retail(raw: pd.DataFrame) -> pd.DataFrame:
    """Clean UCI Online Retail rows without inventing missing stock or cost fields."""
    df = raw.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    aliases = {"invoiceno":"invoice_no", "stockcode":"stock_code", "invoicedate":"invoice_date",
               "unitprice":"unit_price", "customerid":"customer_id"}
    df = df.rename(columns=aliases)
    required = {"invoice_no", "stock_code", "quantity", "invoice_date", "unit_price"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Online Retail data missing required columns: {sorted(missing)}")
    df["invoice_no"] = df["invoice_no"].astype("string").str.strip()
    df["stock_code"] = df["stock_code"].astype("string").str.strip()
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    df = df.dropna(subset=["invoice_no", "stock_code", "quantity", "unit_price", "invoice_date"])
    df = df.drop_duplicates()
    df["is_cancellation"] = df["invoice_no"].str.upper().str.startswith("C", na=False)
    df["line_revenue_gbp"] = df["quantity"] * df["unit_price"]
    df["transaction_type"] = np.select(
        [df["is_cancellation"], df["quantity"] < 0, df["unit_price"] <= 0],
        ["cancellation", "negative_quantity", "non_positive_price"], default="sale")
    # Keep cancellation/negative rows for return analysis; exclude from positive sales.
    df["net_sales_gbp"] = np.where((df["transaction_type"] == "sale") & (df["quantity"] > 0),
                                   df["line_revenue_gbp"], 0.0)
    df["month"] = df["invoice_date"].dt.to_period("M").astype(str)
    return df


def clean_supplier_invoices(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalize published supplier payment records; source column mapping is explicit."""
    df = raw.copy()
    df.columns = [str(c).strip().lower().replace("\\n", " ").replace("_", " ") for c in df.columns]
    compact = {c: c.replace(" ", "") for c in df.columns}
    df = df.rename(columns={c: compact[c] for c in df.columns})
    aliases = {
        "suppliername":"supplier", "supplier":"supplier", "invoicedate":"invoice_date",
        "dateofinvoice":"invoice_date", "invoiceref":"invoice_reference", "invoicereference":"invoice_reference",
        "grossvalue":"invoice_amount", "grossinvoicevalue":"invoice_amount", "invoicegrossvalue":"invoice_amount",
        "duedate":"due_date", "dateinvoiceshouldhavebeenpaidby":"due_date", "cleareddate":"payment_date",
        "paymentdate":"payment_date", "actualpaymentdate":"payment_date"
    }
    df = df.rename(columns={c: aliases[c] for c in df.columns if c in aliases})
    if "invoice_amount" not in df.columns:
        candidates = [c for c in df.columns if "amount" in c or "value" in c]
        if candidates: df = df.rename(columns={candidates[0]: "invoice_amount"})
    for col in ["invoice_date", "due_date", "payment_date"]:
        if col in df.columns: df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
    if "invoice_amount" in df.columns:
        df["invoice_amount"] = (df["invoice_amount"].astype(str).str.replace(r"[^0-9.\\-]", "", regex=True)
                                .replace("", np.nan).pipe(pd.to_numeric, errors="coerce"))
    if "due_date" in df.columns and "payment_date" in df.columns:
        df["days_after_due"] = (df["payment_date"] - df["due_date"]).dt.days
        df["is_late"] = df["days_after_due"] > 0
    elif "invoice_date" in df.columns and "payment_date" in df.columns:
        df["days_from_invoice_to_payment"] = (df["payment_date"] - df["invoice_date"]).dt.days
    return df.drop_duplicates()
