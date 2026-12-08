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


def build_recommendations(sec_summary: pd.DataFrame, supplier_payments: pd.DataFrame,
                          products: pd.DataFrame) -> pd.DataFrame:
    """Create evidence-linked prompts only when the relevant source metrics exist."""
    recs: list[dict] = []
    if len(sec_summary) >= 2 and "gross_margin_pct" in sec_summary:
        ordered = sec_summary.dropna(subset=["gross_margin_pct"]).sort_values("fiscal_year")
        if len(ordered) >= 2:
            prev, latest = ordered.iloc[-2], ordered.iloc[-1]
            delta = float(latest["gross_margin_pct"] - prev["gross_margin_pct"])
            if delta < 0:
                recs.append({"domain":"financial_performance",
                    "finding":f"Gross margin declined by {abs(delta):.2f} percentage points from FY{int(prev['fiscal_year'])} to FY{int(latest['fiscal_year'])}.",
                    "recommended_action":"Review cost-of-revenue movements, product mix and pricing for the latest fiscal year.",
                    "evidence_metric":"gross_margin_pct",
                    "limitation":"SEC reported tags and fiscal periods should be checked against the underlying filing."})
    if len(sec_summary) and {"operating_cash_flow", "net_income"}.issubset(sec_summary.columns):
        latest = sec_summary.sort_values("fiscal_year").iloc[-1]
        if pd.notna(latest["operating_cash_flow"]) and pd.notna(latest["net_income"]) and latest["operating_cash_flow"] < latest["net_income"]:
            recs.append({"domain":"cash_flow",
                "finding":f"FY{int(latest['fiscal_year'])} operating cash flow was below net income.",
                "recommended_action":"Review working-capital movements and non-cash earnings adjustments in the annual filing.",
                "evidence_metric":"operating_cash_flow_vs_net_income",
                "limitation":"This is a screening signal, not proof of a liquidity shortfall."})
    if "is_late" in supplier_payments.columns and "supplier" in supplier_payments.columns and "invoice_amount" in supplier_payments.columns:
        late = supplier_payments[supplier_payments["is_late"] == True]
        if not late.empty:
            by_supplier = late.groupby("supplier", dropna=False)["invoice_amount"].sum().sort_values(ascending=False)
            supplier, value = str(by_supplier.index[0]), float(by_supplier.iloc[0])
            recs.append({"domain":"supplier_payments",
                "finding":f"{supplier} has the largest gross value ({value:,.2f}) among suppliers in the published late-payment extract.",
                "recommended_action":"Review invoice approval and payment workflow for this supplier; compare with the complete AP ledger before prioritizing policy changes.",
                "evidence_metric":"late_extract_gross_value_by_supplier",
                "limitation":"Barnet extract contains late-payment records only and is not an all-invoice denominator."})
    if not products.empty and {"stock_code", "units_sold", "units_per_active_day"}.issubset(products.columns):
        row = products.sort_values("units_sold", ascending=False).iloc[0]
        recs.append({"domain":"retail_operations",
            "finding":f"SKU {row['stock_code']} has the highest observed unit movement ({int(row['units_sold']):,} units; {float(row['units_per_active_day']):.2f} units per active day).",
            "recommended_action":"Review this SKU's current stock, supplier lead time and replenishment policy before changing reorder levels.",
            "evidence_metric":"sku_units_and_active_day_velocity",
            "limitation":"Transaction sales are not inventory-on-hand; stockout and optimal reorder quantities cannot be calculated from this source."})
    return pd.DataFrame(recs, columns=["domain", "finding", "recommended_action", "evidence_metric", "limitation"])
