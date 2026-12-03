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

> **Note:** The dataset appears synthetic, with near-uniform distributions across regions, models, fuel types, and price ranges. Results describe this file, not BMW's actual sales.

![BMW Power BI dashboard](dashboard_preview.png)

## Repository structure

```
.
├── README.md
├── process_bmw.py
├── bmw_digital_sales_2010_2024.csv   # processed output
├── BMW_Global_Sales_Executive_Dashboard.pbix
├── dashboard_preview.png
├── report_preview.png
├── weekly_summary_sample.html
├── LICENSE
└── BMW Sales Analytics & AI Automation.json   # n8n workflow
```

The raw source file, `BMW sales data (2010-2024).csv`, is not included. Download it as described in Setup.

## Data

**Source:** Youssef Kandil, [BMW Sales 2010–2024 on Kaggle](https://www.kaggle.com/datasets/y0ussefkandil/bmw-sales2010-2024), CC0 (public domain). 50,000 records.

**Unit note:** Each row is a batch of vehicles, not a single car. Summing raw volume overstates real vehicles sold, so volume is reported as batch units, and averages and shares are used where possible.

## Definitions

Both the pipeline and the workflow use these definitions. Do not change one without the other.

| Metric | Definition |
|---|---|
| Total batch revenue | Sum of `Total_Revenue`, where `Total_Revenue = Price_USD × Sales_Volume` |
| Total sales volume | Sum of `Sales_Volume` (batch units, not vehicles) |
| Average vehicle price | Simple mean of `Price_USD` (not revenue-weighted) |
| EV/Hybrid share | Sum of `Sales_Volume` where `Fuel_Type` is Electric or Hybrid, divided by total `Sales_Volume`. Overall 50.4%; yearly values range from 49.0% to 51.3%. |

## Part 1: Pandas pipeline and Power BI dashboard

`process_bmw.py` reads the raw CSV, adds `Total_Revenue`, renames `Model` to `Vehicle_Model`, and writes `bmw_digital_sales_2010_2024.csv`.

The dashboard answers four questions:

| Question | Dashboard page |
|---|---|
| Which regions drive revenue, and is it concentrated? | Regional Revenue Breakdown |
| Which models sell the most? | Model Analytics |
| How is the powertrain mix changing? | Powertrain Analytics |
| How have volume and revenue trended year over year? | Year slicer and KPI banner |

Findings in this dataset:
- Electric plus Hybrid share stays near 50% from 2010 to 2024, between 49.0% and 51.3% in each year.

Dashboard measures: Total Sales Volume, Average Batch Revenue, Regional Revenue Share %, Powertrain Share %.

## Part 2: n8n KPI report workflow

The workflow reads the sales data from Google Sheets, validates each row, builds a Region + Year KPI table, asks an LLM to write a summary of that table, and emails an HTML report through Gmail. Each run is also logged to a separate spreadsheet.

```
Schedule Trigger (weekly) / Manual Trigger
  → Get row(s) in sheet      (Google Sheets: data tab)
  → Validate Data            (rows missing required fields are excluded and counted)
  → Aggregate KPI Table      (total revenue, units, and simple average price per Region + Year)
  → AI Summary LLM           (OpenAI gpt-4o-mini, JSON output)
  → Parse & Fallback         (JSON parse; falls back to "insufficient data" if parsing fails)
  → Code in JavaScript       (builds the HTML email from the KPI table)
  → Send Gmail               (HTML body)

Parse & Fallback → Google Sheets Log (separate "BMW Weekly Sales Log" spreadsheet, one row per run)
```

**Design decisions**
- **Validation before aggregation.** Rows missing required fields, or with a non-numeric revenue, are excluded and counted, so they don't skew totals.
- **LLM for wording.** The model receives the computed KPI table and the pre-computed highlights, and is instructed to copy numbers from them. The arithmetic happens in code, not in the model.
- **JSON parse with fallback.** If the LLM response can't be parsed as JSON, the email still goes out with an "insufficient data" message rather than failing silently.
- **Separate log spreadsheet.** Run summaries are written to their own sheet, so they can't be read back in as sales records.

**Sample output:** [`weekly_summary_sample.html`](weekly_summary_sample.html) is the email body from a test run on the full dataset. [View the rendered report](https://htmlpreview.github.io/?https://github.com/Vixtoe/bmw-sales-reporting-kpi-automation/blob/main/weekly_summary_sample.html).

![Weekly BMW sales KPI report](report_preview.png)

The report contains the date range, total batch revenue, rejected row count, three highlights each traced to one Region + Year row, a recommended action, and the full KPI table (6 regions × 15 years = 90 rows).

## Reconciliation check

The pipeline and the workflow use the same definitions, so their totals should match. Results from running `process_bmw.py` on the full dataset:

| Check | Expected value |
|---|---|
| Total batch revenue | $19,012,242,534,459 |
| Highest-revenue Region + Year | Europe 2022 ($235,580,072,926) |
| Lowest-revenue Region + Year | North America 2012 ($180,204,716,918) |
| Highest average price (Region + Year) | North America 2015 ($77,465.06) |

To check the total yourself:

```bash
python3 -c "import pandas as pd; df = pd.read_csv('bmw_digital_sales_2010_2024.csv'); print(f\"{df['Total_Revenue'].sum():,.0f}\")"
```

## Setup

**Pipeline**
1. Download the source dataset from [Kaggle](https://www.kaggle.com/datasets/y0ussefkandil/bmw-sales2010-2024) and save it in the project folder as `BMW sales data (2010-2024).csv`.
2. Install pandas: `pip install pandas`
3. Run: `python process_bmw.py`. This writes `bmw_digital_sales_2010_2024.csv`.
4. Optional: open `BMW_Global_Sales_Executive_Dashboard.pbix` in Power BI Desktop and refresh it from the processed CSV.

**Workflow**
1. In Google Sheets, create a data tab named `bmw_digital_sales_2010_2024.csv`, which is the name the workflow's Sheet node expects. Give it these columns: `Vehicle_Model`, `Year`, `Region`, `Price_USD`, `Sales_Volume`, and `Total_Revenue`. Load the processed CSV into it. The file also contains other columns, such as `Fuel_Type` and `Color`, which the workflow ignores.
2. Create a second spreadsheet named "BMW Weekly Sales Log" with a tab named `Log`.
3. In n8n, choose **Import from File** and select the workflow JSON in this repo.
4. Reconnect the Google Sheets, OpenAI, and Gmail credentials, and select your own spreadsheets and recipient address in the nodes.
5. Run it manually once to check the email. The Schedule Trigger then runs it weekly.

## Limitations

- The dataset is a static 50,000-row export, not a live feed.
- Average price is a simple mean of listed prices, not revenue-weighted.
- The dataset appears synthetic. The analysis demonstrates the pipeline and method, not real market conclusions.
- The recommended action is generated by the LLM. Treat it as a suggestion to investigate, not a verified decision.
- Total revenue is batch revenue in this dataset. It is not BMW's reported revenue.
- Fuel type counts are almost evenly split, so the stable EV/Hybrid share reflects this dataset's structure, not a real market trend.
- The dashboard .pbix may not match the processed CSV until it's refreshed.

## Possible extensions

- YoY growth and forecast views
- Targets-versus-actuals page
- Row-level security by region
- Revenue-weighted average price

## License

MIT. See [LICENSE](LICENSE).
