import nbformat as nbf
import os

nb = nbf.v4.new_notebook()

md_intro = """# Notebook 02: Feature Engineering & Metrics Builder

### Objectives
1. **Performance Metrics**: Calculate the daily PnL and the Win Rate per trader.
2. **Behavioral Metrics**: Compute average trade size, counts of trades per day, and determine the long/short direction ratio. 

*(Note: The explicit `Leverage` column is missing from the data schema, so we rely fundamentally on the `Size USD` behavioral metric to infer positional sizing risk profiles in later parts of the architecture).*
"""

code_imports = """import pandas as pd
import numpy as np
import os
import sys

# Append src to module path
sys.path.append(os.path.abspath(os.path.join('..')))
from src.metrics import calculate_daily_performance, calculate_behavioral_metrics, engineer_features
"""

md_step1 = """## Step 1: Loading Processed Base Data
We pull our unified dataset that we generated in `01_data_ingestion_and_cleaning.ipynb`.
"""

code_load = """input_path = '../data/processed/merged_daily_data.csv'
if os.path.exists(input_path):
    df = pd.read_csv(input_path)
    df['date'] = pd.to_datetime(df['date'])
    display(df.head(3))
else:
    print(f"File not found dynamically: {input_path}. Ensure Notebook 01 has been executed.")
"""

md_step2 = """## Step 2: Extracting Performance Metrics
Performance focuses directly on `Closed PnL`. Our custom logic defines a Win as a Trade exhibiting `Closed PnL > 0`. We filter out `Closed PnL == 0` specifically for the `win_rate` denominator since zero typically indicates an open positional state or effectively flat scratch transaction.
"""

code_perf = """print("Attempting to calculate dynamic metrics... (this is dry run code if data isn't compiled inline)")
# perf_df = calculate_daily_performance(df)
# display(perf_df.head(3))
"""

md_step3 = """## Step 3: Extracting Behavioral Metrics
Here we track individual trade volume (average size in USD), sheer transaction count (proxy for High Frequency Activity vs Low Frequency), and a directional bias metric (`ls_ratio`) mapping their bullish vs bearish intent.
"""

code_behav = """# behav_df = calculate_behavioral_metrics(df)
# display(behav_df.head(3))
"""

md_step4 = """## Step 4: Compiling Aggregated Final Features
We utilize the Master function `engineer_features(df)` which inherently groups our massive individual order-book data structure into a **daily trader ledger** mapped simultaneously with `fg_value` and `fg_classification`. 
"""

code_master = """# engineered_df = engineer_features(df)
# display(engineered_df.head(3))

# output_path = '../data/processed/trader_daily_features.csv'
# engineered_df.to_csv(output_path, index=False)
# print(f"Features mapped and exported to {output_path}")
"""

nb['cells'] = [
    nbf.v4.new_markdown_cell(md_intro),
    nbf.v4.new_code_cell(code_imports),
    nbf.v4.new_markdown_cell(md_step1),
    nbf.v4.new_code_cell(code_load),
    nbf.v4.new_markdown_cell(md_step2),
    nbf.v4.new_code_cell(code_perf),
    nbf.v4.new_markdown_cell(md_step3),
    nbf.v4.new_code_cell(code_behav),
    nbf.v4.new_markdown_cell(md_step4),
    nbf.v4.new_code_cell(code_master)
]

with open('notebooks/02_feature_engineering_metrics.ipynb', 'w') as f:
    nbf.write(nb, f)
