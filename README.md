# BMW Sales Reporting & KPI Automation

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-0078D4?style=for-the-badge)
![n8n](https://img.shields.io/badge/n8n-workflow-EA4B71?style=for-the-badge&logo=n8n&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-LLM%20summary-412991?style=for-the-badge&logo=openai&logoColor=white)
![Google Sheets](https://img.shields.io/badge/Google%20Sheets-data%20%26%20log-34A853?style=for-the-badge&logo=googlesheets&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-delivery-EA4335?style=for-the-badge&logo=gmail&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)

An end-to-end sales reporting project on a 50,000-record BMW sales dataset (2010–2024). A Pandas pipeline feeds a Power BI dashboard, and an n8n workflow validates the same data, builds a KPI table, and emails an HTML report.

> **Note:** The dataset appears synthetic, with near-uniform distributions across regions, models, and price ranges. Results describe this file, not BMW's actual sales.

## Repository structure

```
.
├── README.md
├── pipeline/            # process_bmw.py: cleans data, adds Total_Revenue, writes the processed CSV
├── dashboard/           # Power BI file and dashboard_preview.png
├── n8n/                 # workflow/bmw_sales_kpi_report.json (credentials removed), report_preview.png, weekly_summary_sample.html
└── data/                # sample rows only, not the full dataset
```

[VERIFY: match these paths to the actual repo before publishing.]

## Data

**Source:** Youssef Kandil, [BMW Sales 2010–2024 on Kaggle](https://www.kaggle.com/datasets/y0ussefkandil/bmw-sales2010-2024), CC0 (public domain). 50,000 records.

**Unit note:** Each row is a batch of vehicles, not a single car. Summing raw volume overstates real vehicles sold, so volume is reported as batch units, and averages and shares are used where possible.

## Definitions

Both the pipeline and the workflow use these definitions. Do not change one without the other.

| Metric | Definition |
|---|---|
| Total batch revenue | Sum of `Total_Revenue`, where `Total_Revenue = Price_USD × Sales_Volume` [VERIFY: confirm the column name in the processed CSV and in the Google Sheet] |
| Total sales volume | Sum of `Sales_Volume` (batch units, not vehicles) |
| Average vehicle price | Simple mean of `Price_USD` (not revenue-weighted) |
| EV/Hybrid share | [VERIFY: insert the exact formula from the pipeline, e.g., sum of `Sales_Volume` where powertrain is Electric or Hybrid ÷ total `Sales_Volume`] |

## Part 1: Pandas pipeline and Power BI dashboard

`process_bmw.py` adds `Total_Revenue`, renames `Model` to `Vehicle_Model`, and writes `data/bmw_digital_sales_2010_2024.csv`.

The dashboard answers four questions:

| Question | Dashboard page |
|---|---|
| Which regions drive revenue, and is it concentrated? | Regional Revenue Breakdown |
| Which models sell the most? | Model Analytics |
| How is the powertrain mix changing? | Powertrain Analytics |
| How have volume and revenue trended year over year? | Year slicer and KPI banner |

Findings in this dataset:
- Revenue is spread across all 6 regions, with no single region dominating.
- Volume is balanced across 11 models. The top 3 (7 Series, i8, X1) account for 27.9% of units.
- Electric plus Hybrid share stays near 50% from 2010 to 2024.

Dashboard measures: Total Sales Volume, Average Batch Revenue, Regional Revenue Share %, Powertrain Share %.

## Part 2: n8n KPI report workflow

The workflow reads the data tab from Google Sheets, validates each row, builds a Region + Year KPI table, asks an LLM for a schema-checked summary, and emails an HTML report through Gmail. Each run is logged to a separate History tab.

```
Schedule / Manual Trigger
  → Google Sheets Read (data tab)
  → Validate Data          (valid rows → output 0; rejects → output 1)
  → Aggregate KPI Table    (totals, units, simple average price per Region + Year)
  → AI Summary LLM         (OpenAI, JSON output, temperature 0)
  → Parse & Fallback       (JSON parse and schema check; falls back to "insufficient data")
  → Build Email            (Code node: builds HTML from the KPI table)
  → Send Gmail             (HTML body, attribution off)

Parse & Fallback → Google Sheets Log (History tab, one row per run)
```

**Design decisions**
- **Validation before aggregation.** Rows with missing fields or non-numeric revenue, units, or price go to a reject output and are counted, so they don't skew totals.
- **LLM for wording, not arithmetic.** The model receives the computed KPI table and must copy its numbers from it. Every value in the output is checked against the table.
- **Schema check with fallback.** If the LLM response isn't valid JSON or doesn't match the expected structure, the email still goes out with the KPI table and an "insufficient data" message.
- **Separate log tab.** Run summaries go to History, so they can't be read back in as sales records.

**Sample output:** [`weekly_summary_sample.html`](n8n/weekly_summary_sample.html) is the email body from a test run on the full dataset. [View the rendered report](https://htmlpreview.github.io/?https://github.com/Vixtoe/bmw-sales-n8n-kpi-report/blob/main/weekly_summary_sample.html).

The report contains the date range, total batch revenue, rejected row count, three insights each traced to one Region + Year row, a recommended action, and the full KPI table (6 regions × 15 years = 90 rows).

## Reconciliation check

The pipeline and the workflow should produce the same totals. To check:

1. Run `python pipeline/process_bmw.py`.
2. Sum `Total_Revenue` in the processed CSV.
3. Compare the result with the total batch revenue in the email report.

Expected reference values from the workflow run:
- Total batch revenue: $19,012,242,534,459
- Highest-revenue row: Europe 2022 ($235,580,072,926)
- Lowest-revenue row: North America 2012 ($180,204,716,918)
- Highest average listed price: North America 2015 ($77,465.06)

[VERIFY: run the pipeline and confirm these four figures match before publishing. If they don't, correct the README to match the pipeline.]

## Setup

**Pipeline**
1. `pip install pandas`
2. `python pipeline/process_bmw.py`
3. Optional: open the .pbix in Power BI Desktop. It may reflect an earlier data load, so refresh it from the processed CSV first. [VERIFY: refresh the .pbix and republish the dashboard.]

**Workflow**
1. Google Sheets: create a `Sheet1` data tab with `Model`, `Year`, `Region`, `Price_USD`, `Sales_Volume`, and `Revenue` [VERIFY: match the column name used in the pipeline]. Create a `History` tab.
2. In n8n, choose **Import from File** and select `n8n/workflow/bmw_sales_kpi_report.json`.
3. Connect Google Sheets, OpenAI, and Gmail. Replace `YOUR_SHEET_ID` and `you@example.com`.
4. Run manually, then check that the email total matches the sum of the KPI table's revenue column.
5. Set the Schedule Trigger interval as needed. The workflow has been tested with manual runs only.

## Limitations

- The dataset is a static 50,000-row export, not a live feed.
- Average price is a simple mean of listed prices, not revenue-weighted.
- The dataset appears synthetic. The analysis demonstrates the pipeline and method, not real market conclusions.
- The recommended action comes from the LLM. Treat it as a suggestion to investigate, not a verified decision.
- Total revenue is batch revenue in this dataset. It is not BMW's reported revenue.
- The dashboard .pbix may not match the processed CSV until it's refreshed.

## Possible extensions

- YoY growth and forecast views
- Targets-versus-actuals page
- Row-level security by region
- Revenue-weighted average price

## License

MIT. See [LICENSE](LICENSE).
