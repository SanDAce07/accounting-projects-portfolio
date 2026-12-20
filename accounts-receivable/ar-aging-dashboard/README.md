# Accounts receivable aging in Tableau

[Download the Tableau workbook](ar-aging.twbx?raw=true) · [View invoice data](aged_invoice_detail_asof_2026-06-30.csv)

**Preview with the 90+ day bucket selected**

![Tableau dashboard of open balances and aging buckets](tableau.png)

Which invoices should collections review first? Open the packaged workbook in Tableau and select an aging bucket. Compare the five largest overdue balances, then use invoice detail to identify the records behind each total. Check the exceptions before contacting a customer.

This simulation uses sample invoices as of June 30, 2026.

## Supporting Excel analysis

The original workbook preserves the formulas and reconciliation checks behind the aging schedule.

## Completed Deliverables
- invoice-level aging dataset
- aging bucket calculations (`Current`, `1-30`, `31-60`, `61-90`, `90+`)
- customer-level summary
- overdue concentration review
- dashboard-ready summary notes
- formula-driven Excel dashboard with KPI cards, charts, exception flags, and reconciliation controls

## Files In This Project
- [AR_Aging_Dashboard_2026-06-30.xlsx](./AR_Aging_Dashboard_2026-06-30.xlsx)
- [sample_ar_aging_data.csv](./sample_ar_aging_data.csv)
- [aged_invoice_detail_asof_2026-06-30.csv](./aged_invoice_detail_asof_2026-06-30.csv)
- [customer_aging_summary_asof_2026-06-30.csv](./customer_aging_summary_asof_2026-06-30.csv)
- [dashboard-summary.md](./dashboard-summary.md)
- [project-notes.md](./project-notes.md)

## Portfolio Highlights
- Converted raw invoice data into a structured aging analysis as of **2026-06-30**.
- Identified high-risk receivables, customer concentration, and balances requiring collection follow-up.
- Created outputs that mirror the type of support schedules used in AR review and cash flow monitoring.

## Excel Dashboard Features
1. Editable `Source Data` input table with validation and room for additional invoices.
2. Formula-driven invoice aging, risk flags, and exception notes.
3. Customer-level aging and collection-priority summary.
4. Dashboard KPIs for total AR, overdue exposure, 90+ balances, and exceptions.
5. Charts for aging mix and top overdue customers.
6. Reconciliation checks with an overall `PASS` / `FAIL` model status.

## Skills Demonstrated
- Accounts receivable review
- Aging analysis
- Reconciliation support
- Excel formulas and pivots
- Management reporting
- Attention to detail in financial data

## Related Work
- [Aging Report Analyzer](https://github.com/SanDAce07/grc-audit-toolkit/blob/main/audit-scripts/aging-report-analyzer.py)
