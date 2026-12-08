from __future__ import annotations
import pandas as pd
import numpy as np


def retail_kpis(df: pd.DataFrame) -> dict:
    sales = df[df["transaction_type"] == "sale"].copy()
    returns = df[df["transaction_type"].isin(["cancellation", "negative_quantity"])].copy()
    return {
        "positive_sales_value_gbp": float(sales["net_sales_gbp"].sum()),
        "units_sold": int(sales["quantity"].clip(lower=0).sum()),
        "unique_products_sold": int(sales.loc[sales["quantity"] > 0, "stock_code"].nunique()),
        "invoice_count": int(sales["invoice_no"].nunique()),
        "return_or_cancellation_rows": int(len(returns)),
        "return_or_cancellation_value_gbp": float(returns["line_revenue_gbp"].abs().sum()),
        "inventory_scope_note": "Sales/return movement proxy only; source has no stock-on-hand, reorder point, or purchase-order balances."
    }


def retail_monthly(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("month", as_index=False)
              .agg(net_sales_gbp=("net_sales_gbp", "sum"), units_sold=("quantity", lambda s: int(s.clip(lower=0).sum())),
                   invoices=("invoice_no", "nunique"), products=("stock_code", "nunique")))


def product_velocity(df: pd.DataFrame) -> pd.DataFrame:
    sales = df[(df["transaction_type"] == "sale") & (df["quantity"] > 0)]
    out = (sales.groupby(["stock_code", "description"], dropna=False, as_index=False)
           .agg(units_sold=("quantity", "sum"), revenue_gbp=("net_sales_gbp", "sum"),
                active_days=("invoice_date", lambda x: x.dt.normalize().nunique()),
                invoice_count=("invoice_no", "nunique")))
    out["units_per_active_day"] = out["units_sold"] / out["active_days"].replace(0, np.nan)
    return out.sort_values("units_sold", ascending=False)


def invoice_payment_kpis(df: pd.DataFrame) -> dict:
    if "is_late" not in df.columns:
        return {"status": "not_calculated", "reason": "A due-date field is required to calculate lateness."}
    valid = df.dropna(subset=["due_date", "payment_date"]).copy()
    if valid.empty:
        return {"status": "no_complete_payment_dates"}
    return {
        "paid_invoice_records_with_dates": int(len(valid)),
        "late_invoice_count": int(valid["is_late"].sum()),
        "late_invoice_rate_pct_within_published_subset": float(valid["is_late"].mean() * 100),
        "denominator_warning": "The published Barnet file is a late-payment extract; this percentage is not an all-invoice late-payment rate.",
        "median_days_after_due": float(valid["days_after_due"].median()),
        "late_invoice_amount": float(valid.loc[valid["is_late"], "invoice_amount"].sum()) if "invoice_amount" in valid else None,
        "total_paid_invoice_amount": float(valid["invoice_amount"].sum()) if "invoice_amount" in valid else None
    }


def sec_fact_frame(companyfacts: dict, tag_groups: dict[str, list[str]]) -> pd.DataFrame:
    """Extract annual SEC companyfacts observations, preserving tag/unit provenance."""
    facts = companyfacts.get("facts", {}).get("us-gaap", {})
    rows = []
    for metric, tags in tag_groups.items():
        for tag in tags:
            if tag not in facts: continue
            for unit, observations in facts[tag].get("units", {}).items():
                for item in observations:
                    if item.get("form") not in {"10-K", "20-F"} or item.get("fp") != "FY": continue
                    rows.append({"metric": metric, "tag": tag, "unit": unit,
                                 "fiscal_year": item.get("fy"), "period_end": item.get("end"),
                                 "value": item.get("val"), "form": item.get("form"),
                                 "filed": item.get("filed"), "frame": item.get("frame")})
            if any(r["metric"] == metric for r in rows): break
    return pd.DataFrame(rows).drop_duplicates(subset=["metric", "period_end", "value", "filed"])


def sec_financial_summary(facts: pd.DataFrame) -> pd.DataFrame:
    if facts.empty:
        return pd.DataFrame(columns=["fiscal_year", "revenue", "cost_of_revenue", "selling_general_admin", "operating_income", "net_income", "operating_cash_flow", "capital_expenditure", "inventory", "gross_profit", "gross_margin_pct", "operating_margin_pct", "net_margin_pct", "inventory_turnover_x", "days_inventory_outstanding"])
    wide = facts.pivot_table(index="fiscal_year", columns="metric", values="value", aggfunc="last").reset_index()
    for col in ["revenue", "cost_of_revenue", "selling_general_admin", "operating_income", "net_income", "operating_cash_flow", "capital_expenditure", "inventory"]:
        if col not in wide: wide[col] = np.nan
    wide["gross_profit"] = wide["revenue"] - wide["cost_of_revenue"]
    wide["gross_margin_pct"] = wide["gross_profit"] / wide["revenue"] * 100
    wide["operating_margin_pct"] = wide["operating_income"] / wide["revenue"] * 100
    wide["net_margin_pct"] = wide["net_income"] / wide["revenue"] * 100
    avg_inventory = (wide["inventory"] + wide["inventory"].shift(1)) / 2
    wide["inventory_turnover_x"] = wide["cost_of_revenue"] / avg_inventory
    wide["days_inventory_outstanding"] = 365 / wide["inventory_turnover_x"]
    wide["free_cash_flow_proxy"] = wide["operating_cash_flow"] - wide["capital_expenditure"]
    wide["sga_pct_revenue"] = wide["selling_general_admin"] / wide["revenue"] * 100
    return wide.sort_values("fiscal_year")
