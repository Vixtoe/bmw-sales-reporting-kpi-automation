import sys
from pathlib import Path

import pandas as pd

RAW_FILE = Path("BMW sales data (2010-2024).csv")
OUTPUT_FILE = Path("bmw_digital_sales_2010_2024.csv")

if not RAW_FILE.exists():
    sys.exit(
        f"Missing {RAW_FILE}. Download the dataset from Kaggle "
        "(https://www.kaggle.com/datasets/y0ussefkandil/bmw-sales2010-2024) "
        "and save it in this folder."
    )

df = pd.read_csv(RAW_FILE)

# Revenue metric: batch revenue = price per vehicle x units in the batch
df["Total_Revenue"] = df["Price_USD"] * df["Sales_Volume"]

# Rename for consistency with the dashboard and the n8n workflow
df = df.rename(columns={"Model": "Vehicle_Model"})

df.to_csv(OUTPUT_FILE, index=False)
print(f"File saved successfully as {OUTPUT_FILE} with {len(df)} rows.")
