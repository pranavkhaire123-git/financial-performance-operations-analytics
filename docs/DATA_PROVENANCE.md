# Data provenance and reproducibility

| Source | Official URL | Local filename | Scope |
|---|---|---|---|
| UCI Online Retail | https://archive.ics.uci.edu/dataset/352/online+retail | data/raw/uci_online_retail.zip | 2010-12-01 to 2011-12-09 |
| Barnet late-payment extract | https://open.barnet.gov.uk/dataset/financial-invoices-late-payments-2g58n | data/raw/barnet_late_supplier_invoices.xlsx | Selected publication period 2024-04-01 to 2025-05-30 |
| SEC Companyfacts | https://data.sec.gov/api/xbrl/companyfacts/CIK0000104169.json | data/raw/sec_companyfacts_walmart.json | Filing history varies by fact |

Raw data is not committed to Git. Record retrieval date, source version, row count and SHA-256 locally when reproducing. SEC output retains tag/form/filed provenance. Barnet data is under the Open Government Licence; UCI Online Retail is CC BY 4.0.
