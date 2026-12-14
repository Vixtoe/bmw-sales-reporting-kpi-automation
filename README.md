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

An end-to-end sales reporting project on a 50,000-record BMW sales dataset (2010–2024). A Pandas pipeline feeds a two-page Power BI dashboard built for non-technical stakeholders, while an n8n workflow validates the same data, builds a Region × Year KPI table, and emails a weekly HTML summary.

> **Note:** The dataset appears synthetic, with near-uniform distributions across regions, models, fuel types, and price ranges. Results describe this file and demonstrate BI and automation design rather than BMW's actual financial performance.

![BMW Power BI Overview Dashboard](screenshots/dashboard_preview.png)

![How to Read This Report: User & Data Literacy Guide](screenshots/report_guide_preview.png)

## The business question

Non-technical stakeholders need a clear view of regional and model sales performance, plus a reliable weekly email summary, without digging through raw spreadsheets or missing silent data-quality errors. This project answers:

- **Regional distribution:** Which global markets generate the highest batch revenue?
- **Model performance:** Which BMW models account for the highest delivery volumes across powertrains?
- **Electrification mix:** How is total volume split between electrified vehicles (Electric + Hybrid) and combustion engines (Petrol + Diesel)?
- **Temporal trends:** How do revenue, batch volume, and average vehicle price shift across years from 2010 to 2024?

## Repository structure

```
.
├── README.md
├── process_bmw.py
├── bmw_digital_sales_2010_2024.csv            # processed output
├── BMW_Global_Sales_Executive_Dashboard.pbix
├── screenshots/
│   ├── dashboard_preview.png                  # Power BI Page 1 (Overview)
│   ├── report_guide_preview.png               # Power BI Page 2 (How to Read This Report)
│   └── report_preview.png                     # Rendered weekly HTML email report
├── weekly_summary_sample.html
├── LICENSE
└── BMW Sales Analytics & AI Automation.json   # n8n workflow
```

The raw source file, `BMW sales data (2010-2024).csv`, is not included. Download it as described in [Setup](#setup).

**View the dashboard:** Open `BMW_Global_Sales_Executive_Dashboard.pbix` in Power BI Desktop (free). The screenshots above show the same pages.

## Data

**Source:** Youssef Kandil, [BMW Sales 2010–2024 on Kaggle](https://www.kaggle.com/datasets/y0ussefkandil/bmw-sales2010-2024), CC0 (public domain). 50,000 records.

**Unit note:** Each row is a batch of vehicles, not a single car. Summing raw volume overstates real vehicles sold, so volume is reported as batch units, and averages and shares are used where possible.

## Definitions

Both the pipeline and the workflow use these definitions. Do not change one without the other.

| Metric | Definition |
| :--- | :--- |
| Total batch revenue | Sum of `Total_Revenue`, where `Total_Revenue = Price_USD × Sales_Volume` |
| Total sales volume | Sum of `Sales_Volume` (batch units, not vehicles) |
| Average batch revenue | Total batch revenue divided by the number of records |
| Average vehicle price | Simple mean of `Price_USD` (not revenue-weighted) |
| EV/Hybrid share | Sum of `Sales_Volume` where `Fuel_Type` is Electric or Hybrid, divided by total `Sales_Volume`. Overall 50.4%; yearly values range from 49.0% to 51.3%. |

## Part 1: Pandas pipeline and Power BI dashboard

`process_bmw.py` reads the raw CSV, adds `Total_Revenue`, renames `Model` to `Vehicle_Model`, and writes `bmw_digital_sales_2010_2024.csv`.

The Power BI report has two pages so non-technical readers can both explore the numbers and understand how to interpret them:

| Report page | Purpose and contents |
| :--- | :--- |
| **Overview** | Year dropdown, KPI cards (`Total Batch Revenue ($)`, `Total Sales Volume`, `Average Batch Revenue ($)`, `Average Vehicle Price ($)`), `Regional Revenue Performance`, `Powertrain Mix by Model (% of Sales Volume)`, and `Powertrain Mix Share (EV/Hybrid: 50.4%)`. |
| **How to Read This Report** | Plain-language guide covering the business questions, how to filter and reset views, metric definitions, and the synthetic-data caveat. |

**Findings in this dataset:**

- Total batch revenue across 2010–2024 is **$19.01T** (`$19,012,242,534,459`) across **253.38M** batch units, with average batch revenue of **$380.24M** and a simple average vehicle price of **$75.03K**.
- Electric plus Hybrid share holds near **50.4%** overall, between **49.0%** and **51.3%** in every year from 2010 to 2024. This is consistent with the near-uniform distribution in the source data.

## Part 2: n8n KPI report workflow

The workflow reads sales data from Google Sheets, validates each row, builds a Region + Year KPI table, asks an LLM to summarize that table, and emails an HTML report through Gmail. Each run is also logged to a separate spreadsheet.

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

- **Validation before aggregation.** Rows missing required fields, or with non-numeric revenue, are excluded and counted, so they don't skew totals.
- **LLM for wording.** The model receives the computed KPI table and pre-computed highlights and is instructed to copy numbers from them. Arithmetic happens in code, not in the model.
- **JSON parse with fallback.** If the LLM response can't be parsed as JSON, the email still goes out with an "insufficient data" message rather than failing silently.
- **Separate log spreadsheet.** Run summaries go to their own sheet, so they can't be read back in as sales records.

**Sample output:** [`weekly_summary_sample.html`](weekly_summary_sample.html) is the email body from a test run on the full dataset. [View the rendered report](https://htmlpreview.github.io/?https://github.com/Vixtoe/bmw-sales-reporting-kpi-automation/blob/main/weekly_summary_sample.html).

![Weekly BMW sales KPI report](screenshots/report_preview.png)

The report contains the date range, total batch revenue, rejected row count, three highlights each traced to one Region + Year row, a recommended action, and the full KPI table (6 regions × 15 years = 90 rows).

The test run shown in the screenshot had no rejected rows, so the validation step is shown in the workflow design rather than in this output sample.

## Reconciliation check

The pipeline and the workflow use the same definitions, so their totals should match. Expected values from running `process_bmw.py` on the full dataset:

| Check | Expected value |
| :--- | :--- |
| Total batch revenue | `$19,012,242,534,459` |
| Highest-revenue Region + Year | Europe 2022 (`$235,580,072,926`) |
| Lowest-revenue Region + Year | North America 2012 (`$180,204,716,918`) |
| Highest average price (Region + Year) | North America 2015 (`$77,465.06`) |

To check the total yourself:

```bash
python3 -c "import pandas as pd; df = pd.read_csv('bmw_digital_sales_2010_2024.csv'); print(f\"{df['Total_Revenue'].sum():,.0f}\")"
```

## Setup

**Pipeline**

1. Download the source dataset from [Kaggle](https://www.kaggle.com/datasets/y0ussefkandil/bmw-sales2010-2024) and save it in the project folder as `BMW sales data (2010-2024).csv`.
2. Install pandas: `pip install pandas`
3. Run `python process_bmw.py`. This writes `bmw_digital_sales_2010_2024.csv`.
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
- The .pbix may not match the processed CSV until it's refreshed.

## Possible extensions

- YoY growth and forecast views
- Targets-versus-actuals page
- Row-level security by region
- Revenue-weighted average price

## Author

Chanoudom Tann · [LinkedIn](https://www.linkedin.com/in/chanoudom-tann-bb4504210) · tannchanoudom@gmail.com

## License

MIT. See [LICENSE](LICENSE).
