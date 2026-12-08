from __future__ import annotations
from pathlib import Path
import os, requests, pandas as pd
from .cleaning import clean_retail, clean_supplier_invoices

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RETAIL_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
BARNET_URL = "https://open.barnet.gov.uk/download/2g58n/mty/Late%20payment%20of%20finance%20invoice%20from%2001.04.24-30.05.25.xlsx"
SEC_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK0000104169.json"


def _download(url: str, dest: Path, headers: dict | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(url, headers=headers or {}, timeout=120)
    response.raise_for_status()
    dest.write_bytes(response.content)
    return dest


def acquire_and_prepare() -> dict[str, Path]:
    """Download source data to data/raw and write cleaned, source-specific datasets."""
    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    retail_zip = RAW / "uci_online_retail.zip"
    if not retail_zip.exists():
        _download(RETAIL_URL, retail_zip)
    import zipfile
    with zipfile.ZipFile(retail_zip) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith((".xlsx", ".csv"))]
        if not names:
            raise ValueError("UCI archive contains no XLSX/CSV data file")
        member = names[0]
        with zf.open(member) as stream:
            raw_retail = (pd.read_excel(stream) if member.lower().endswith(".xlsx")
                          else pd.read_csv(stream, encoding_errors="replace"))
    retail = clean_retail(raw_retail)
    retail_path = PROCESSED / "retail_transactions_clean.csv"
    retail.to_csv(retail_path, index=False)

    barnet_file = RAW / "barnet_late_supplier_invoices.xlsx"
    if not barnet_file.exists():
        _download(BARNET_URL, barnet_file)
    xls = pd.ExcelFile(barnet_file)
    raw_ap = pd.read_excel(barnet_file, sheet_name=xls.sheet_names[0])
    ap = clean_supplier_invoices(raw_ap)
    ap_path = PROCESSED / "supplier_invoice_payments_clean.csv"
    ap.to_csv(ap_path, index=False)

    user_agent = os.getenv("SEC_USER_AGENT")
    if not user_agent:
        raise EnvironmentError("Set SEC_USER_AGENT to your name and contact email before calling SEC Companyfacts.")
    sec_path = RAW / "sec_companyfacts_walmart.json"
    if not sec_path.exists():
        _download(SEC_URL, sec_path, {"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
    return {"retail": retail_path, "supplier_invoices": ap_path, "sec_companyfacts": sec_path}
