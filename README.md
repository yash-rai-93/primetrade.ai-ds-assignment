# 📈 Bitcoin Market Sentiment & Hyperliquid Trader Behavior Analysis

> **A production-grade data science repository analyzing the correlation between Bitcoin Fear/Greed sentiment and trader performance on the Hyperliquid exchange — built for the Primetrade.ai Data Science Assignment.**

---

## 🎯 Project Objective

This project investigates whether and how Bitcoin market sentiment (Fear vs. Greed) influences real trader behavior and outcomes on the Hyperliquid perpetuals exchange. The analysis goes beyond surface-level correlation, employing unsupervised clustering and supervised machine learning to extract **actionable, quantitative trading strategies** from raw behavioral data.

---

## 🧱 Repository Structure

```
primetrade.ai ds assignment/
├── app/
│   └── main.py                    # Streamlit interactive dashboard (Bonus 3)
├── data/
│   ├── raw/                       # Source datasets (see Data Sources below)
│   └── processed/                 # Cleaned and engineered feature CSVs
│       ├── trader_daily_features.csv
│       └── trader_clusters.csv
├── notebooks/
│   ├── 01_data_ingestion_and_cleaning.ipynb
│   ├── 02_feature_engineering_metrics.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   ├── 04_clustering_archetypes.ipynb    # Bonus 1: PCA + K-Means
│   └── 05_predictive_modeling.ipynb      # Bonus 2: XGBoost Forecasting
├── outputs/
│   ├── charts/                    # All exported PNG + interactive HTML charts
│   └── tables/                    # Trader segment mapping CSVs
├── src/
│   ├── data_loader.py             # Memory-efficient chunked ingestion
│   ├── metrics.py                 # Feature engineering module
│   ├── visualizations.py          # Premium matplotlib/seaborn chart suite
│   ├── clustering.py              # PCA + K-Means pipeline (Bonus 1)
│   └── models.py                  # XGBoost training & evaluation (Bonus 2)
├── WRITEUP.md                     # Part C: Actionable strategy formulations
├── requirements.txt
└── README.md
```

---

## 📦 Data Sources

| Dataset | Description |
|---|---|
| `fear_greed_index.csv` | Daily Bitcoin Fear/Greed Index with numeric value and text classification |
| `historical_data.csv` | High-frequency Hyperliquid trader ledger (~211k+ rows) containing account, symbol, execution price, size, side, timestamp, and start position |

Place raw files in `data/raw/` before running any notebooks.

---

## ⚙️ Setup & Installation

**1. Clone the repository**
```bash
git clone <repo-url>
cd "primetrade.ai ds assignment"
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**Dependencies include:** `pandas`, `numpy`, `scikit-learn`, `xgboost`, `plotly`, `matplotlib`, `seaborn`, `streamlit`, `jupyter`

---

## 🚀 Running the Pipeline

Execute notebooks **in order** for a fully reproducible end-to-end run:

```bash
# Step 1: Data Ingestion & Cleaning
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_ingestion_and_cleaning.ipynb

# Step 2: Feature Engineering
jupyter nbconvert --to notebook --execute --inplace notebooks/02_feature_engineering_metrics.ipynb

# Step 3: Exploratory Data Analysis
jupyter nbconvert --to notebook --execute --inplace notebooks/03_exploratory_data_analysis.ipynb

# Step 4: Behavioral Clustering (Bonus 1)
jupyter nbconvert --to notebook --execute --inplace notebooks/04_clustering_archetypes.ipynb

# Step 5: Predictive Modeling (Bonus 2)
jupyter nbconvert --to notebook --execute --inplace notebooks/05_predictive_modeling.ipynb
```

**Or open them individually in Jupyter / VS Code and run cell-by-cell for interactive exploration.**

---

## 🖥️ Launching the Interactive Dashboard (Bonus 3)

```bash
streamlit run app/main.py
```

Then navigate to **[http://localhost:8501](http://localhost:8501)**.

The dashboard features a custom **"Deep Space Blue / Gold" Bloomberg-terminal aesthetic** with glassmorphism UI and four tabs:

| Tab | Contents |
|---|---|
| 📊 Executive Overview | Global KPIs: total accounts, trades processed, aggregated PnL |
| 📈 Advanced Analytics | Static behavioral charts and XGBoost Feature Importance |
| 🌐 3D Archetype Explorer | **Interactive** Plotly 3D cluster map — drag, zoom, and inspect behavioral archetypes |
| 🧠 Actionable Strategies | Formal "Rules of Thumb" extracted from statistical analysis |

---

## 🔬 Methodology Overview

### Phase 1 — Data Ingestion & Cleaning (`NB01`)
- Memory-efficient chunked reading (50k rows) for large historical datasets.
- Resolved UNIX millisecond timestamps to UTC dates.
- Profiled missing values and duplicates with documented handling decisions.
- Inner merge of sentiment and trader datasets at the **daily level**.

### Phase 2 — Feature Engineering (`NB02`)
Computed per-trader, per-day behavioral metrics:

| Feature | Definition |
|---|---|
| `daily_pnl` | Net profit/loss per account per day |
| `win_rate` | Fraction of closed trades with positive PnL |
| `num_trades` | Total daily transaction count |
| `avg_size_usd` | Mean USD notional value per trade |
| `ls_ratio` | Long-to-Short directional bias ratio |

### Phase 3 — Exploratory Data Analysis (`NB03`)
- Side-by-side Fear vs. Greed distributions for PnL and Win Rate with embedded median annotations.
- Behavioral shift analysis (frequency, position sizing, directional bias) across sentiment states.
- Heuristic trader segmentation baseline for comparison against ML clusters.

### Phase 4 — Unsupervised Clustering: Bonus 1 (`NB04`)
- **StandardScaler** normalization to prevent scale bias.
- **PCA** reducing 4-dimensional behavioral space into 3 orthogonal principal components (visualized as variance explained).
- **Elbow Method + Silhouette Score** dual-axis validation chart to mathematically justify **K=4**.
- K-Means producing 4 distinct behavioral archetypes, exported to `trader_clusters.csv`.
- **Interactive Plotly 3D scatter plot** saved to `outputs/charts/3D_Cluster_Map.html`.

### Phase 5 — Predictive Modeling: Bonus 2 (`NB05`)
- Chronological **time-series shift** of `daily_pnl` by 1 day, per account, to produce `next_day_pnl` without future data leakage.
- 3-Bucket classification target: `0 = Loss`, `1 = Small Win`, `2 = High Profit`.
- **XGBoost Classifier** (`n_estimators=100`, `max_depth=4`, `learning_rate=0.05`, `subsample=0.8`) trained on a strict chronological 80/20 split.
- Feature set: `num_trades`, `avg_size_usd`, `win_rate`, `ls_ratio`, `fg_value` (Fear/Greed index), and `Cluster_ID` from Bonus 1.
- Feature Importance chart exported to `outputs/charts/xgboost_feature_importance.png`.

---

## 🧠 Key Findings & Actionable Strategies

See [`WRITEUP.md`](./WRITEUP.md) for the full analytical write-up. The two primary strategies derived:

### Strategy 1: Dynamic De-leveraging for 'Active Whales' During Extreme Fear
> When the Fear/Greed Index enters the "Fear" bracket, accounts classified as High-Vol Active Whales should automatically **reduce position sizing by ~35%** and cap daily trade frequency. PnL variance and drawdown risk for this cohort spike asymmetrically during fear regimes.

### Strategy 2: Contrarian Liquidity Provisioning Against 'High-Freq Retail' During Greed
> 'Low-Vol Active (High-Freq Retail)' traders radically increase transaction volume during Greed days but show the weakest next-day profitability signal per XGBoost. Sophisticated market-making algorithms can **profitably absorb their flow** by acting as the contrarian counter-party during irrational exuberance.

---

## 📊 Output Artifacts

| File | Description |
|---|---|
| `outputs/charts/performance_by_sentiment.png` | PnL & Win Rate distributions: Fear vs. Greed |
| `outputs/charts/behavioral_shifts.png` | Trade frequency, directional bias, sizing: Fear vs. Greed |
| `outputs/charts/trader_segments.png` | 2D quadrant segmentation map |
| `outputs/charts/3D_Cluster_Map.html` | Interactive 3D PCA cluster explorer |
| `outputs/charts/xgboost_feature_importance.png` | Feature importance from XGBoost model |
| `data/processed/trader_daily_features.csv` | Full daily behavioral feature ledger |
| `data/processed/trader_clusters.csv` | K-Means archetype mapping per account |

---

## 🏗️ Architecture Principles

- **Modular Design**: All core logic lives in `src/` modules. Notebooks are thin, documented execution layers.
- **Reproducibility**: Every processing step is deterministic (fixed `random_state=42`). Run once or run ten times — results are identical.
- **No Data Leakage**: Time-series splits are strictly chronological. `next_day_pnl` is only shifted *within* individual account groups.
- **Memory Efficiency**: Raw data is chunked at 50k rows to ensure the pipeline runs on consumer hardware.

---

## 📋 Assignment Completion Checklist

| Requirement | Status |
|---|---|
| Data Ingestion & Cleaning | ✅ |
| Feature Engineering (PnL, Win Rate, Frequency, Bias, Sizing) | ✅ |
| EDA — Sentiment Performance Analysis | ✅ |
| EDA — Behavioral Shift Analysis | ✅ |
| EDA — Trader Segmentation | ✅ |
| Part C — Actionable Strategy Formulation | ✅ |
| **Bonus 1** — PCA + K-Means Unsupervised Clustering | ✅ |
| **Bonus 2** — XGBoost Next-Day Prediction Model | ✅ |
| **Bonus 3** — Streamlit Interactive Dashboard | ✅ |

---

## 🤝 Contact

Built for the **Primetrade.ai Data Science Assessment**.

