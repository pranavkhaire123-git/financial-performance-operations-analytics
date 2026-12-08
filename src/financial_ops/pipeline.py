from __future__ import annotations
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo
from .analysis import retail_kpis, retail_monthly, product_velocity, invoice_payment_kpis, sec_fact_frame, sec_financial_summary, build_recommendations
from .sources import acquire_and_prepare, ROOT

TAG_GROUPS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenues"],
    "cost_of_revenue": ["CostOfRevenue", "CostOfGoodsAndServicesSold"],
    "selling_general_admin": ["SellingGeneralAndAdministrativeExpense"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capital_expenditure": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "inventory": ["InventoryNet"]
}


def _write_excel(path: Path, sheets: dict[str, pd.DataFrame], kpis: dict) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Executive Summary"
    ws.append(["Financial Performance & Operations Intelligence"])
    ws.append(["KPI", "Value / Status"])
    for key, value in kpis.items():
        ws.append([key, value if not isinstance(value, (dict, list)) else json.dumps(value)])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF", size=14)
        cell.fill = PatternFill("solid", fgColor="17365D")
    for cell in ws[2]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="4472C4")
    ws.freeze_panes = "A3"
    ws.column_dimensions["A"].width = 38
    ws.column_dimensions["B"].width = 80
    for name, df in sheets.items():
        sh = wb.create_sheet(name[:31])
        sh.append(list(df.columns))
        for row in df.itertuples(index=False, name=None):
            sh.append([None if pd.isna(v) else (v.to_pydatetime() if hasattr(v, "to_pydatetime") else v) for v in row])
        sh.freeze_panes = "A2"
        if len(df.columns):
            ref = f"A1:{sh.cell(row=max(1, len(df)+1), column=len(df.columns)).coordinate}"
            table_name = ("T" + "".join(c for c in name.title() if c.isalnum()))[:250]
            tab = Table(displayName=table_name, ref=ref)
            tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True, showColumnStripes=False)
            sh.add_table(tab)
            for col in sh.columns:
                letter = col[0].column_letter
                sh.column_dimensions[letter].width = min(max(max(len(str(c.value or "")) for c in col[:100])+2, 12), 34)
    wb.save(path)


def run_pipeline() -> dict:
    paths = acquire_and_prepare()
    retail = pd.read_csv(paths["retail"], parse_dates=["invoice_date"])
    ap_columns = pd.read_csv(paths["supplier_invoices"], nrows=0).columns
    ap_dates = [c for c in ["invoice_date", "due_date", "payment_date"] if c in ap_columns]
    ap = pd.read_csv(paths["supplier_invoices"], parse_dates=ap_dates)
    sec = json.loads(paths["sec_companyfacts"].read_text(encoding="utf-8"))
    kpis = {
        "retail": retail_kpis(retail),
        "supplier_payment": invoice_payment_kpis(ap),
        "sec_company": {"name": sec.get("entityName"), "cik": sec.get("cik"),
                        "financial_statement_metrics": "Extracted from SEC companyfacts; periods/tags retained."}
    }
    monthly = retail_monthly(retail)
    products = product_velocity(retail)
    facts = sec_fact_frame(sec, TAG_GROUPS)
    sec_summary = sec_financial_summary(facts)
    recommendations = build_recommendations(sec_summary, ap, products)
    outputs = ROOT / "outputs"
    outputs.mkdir(exist_ok=True)
    monthly.to_csv(outputs / "retail_monthly_kpis.csv", index=False)
    products.to_csv(outputs / "product_velocity.csv", index=False)
    ap.to_csv(outputs / "supplier_payment_analysis.csv", index=False)
    facts.to_csv(outputs / "sec_annual_financial_facts.csv", index=False)
    sec_summary.to_csv(outputs / "sec_annual_financial_summary.csv", index=False)
    recommendations.to_csv(outputs / "business_recommendations.csv", index=False)
    (outputs / "kpi_summary.json").write_text(json.dumps(kpis, indent=2, default=str), encoding="utf-8")
    sns.set_theme(style="whitegrid")
    if not monthly.empty:
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.lineplot(data=monthly, x="month", y="net_sales_gbp", ax=ax)
        ax.set(title="Retail net sales by month (GBP)", xlabel="Month", ylabel="Net sales (GBP)")
        ax.tick_params(axis="x", rotation=60)
        fig.tight_layout()
        fig.savefig(outputs / "retail_monthly_sales.png", dpi=160)
        plt.close(fig)
    if not products.empty:
        top = products.head(15).sort_values("units_sold")
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.barplot(data=top, x="units_sold", y="stock_code", ax=ax)
        ax.set(title="Top 15 products by units sold", xlabel="Units", ylabel="Stock code")
        fig.tight_layout()
        fig.savefig(outputs / "top_products_by_units.png", dpi=160)
        plt.close(fig)
    _write_excel(outputs / "financial_operations_report.xlsx", {
        "Retail Monthly": monthly, "Product Velocity": products.head(500),
        "Supplier Payments": ap, "SEC Annual Facts": facts, "SEC Financial Summary": sec_summary, "Recommendations": recommendations
    }, kpis)
    return {"outputs": str(outputs), "retail_rows": len(retail), "supplier_invoice_rows": len(ap),
            "sec_fact_rows": len(facts), "kpis": kpis}
