# PrimeTrade.ai — Trader Performance vs Market Sentiment

> **Assignment** | Data Science / Analytics Intern

Analysis of how Bitcoin market sentiment (Fear & Greed Index) relates to trader
behavior and performance on the Hyperliquid DEX.

## Datasets

| Dataset | Rows | Columns | Period |
|---------|------|---------|--------|
| Bitcoin Fear & Greed Index | 2,644 | 4 (timestamp, value, classification, date) | Feb 2018 – May 2025 |
| Hyperliquid Historical Trader Data | 211,224 | 16 (Account, Coin, Closed PnL, Side, Direction, Leverage, Fee, etc.) | May 2023 – May 2025 |

After merging on date: **479 matched trading days**, **32 unique traders**

## Project Structure

```
primetrade-assignment/
├── notebook.ipynb            ← full analysis (Parts A, B, C + Bonus)
├── dashboard.py              ← interactive Streamlit dashboard
├── README.md
├── WRITEUP.md
├── requirements.txt
├── fear_greed_index.csv
├── historical_data.csv
└── outputs/
    ├── merged.csv                        ← daily aggregated data
    ├── trader_stats.csv                  ← per-trader metrics + archetypes
    ├── closing.csv                       ← closing trades with PnL
    ├── behavior_by_sentiment.png         ← 6-panel behavior chart
    ├── trader_segments.png               ← high/low leverage, frequent/infrequent
    ├── heatmap_segment_sentiment.png     ← PnL heatmap: segment × sentiment
    ├── timeseries_pnl_fg.png             ← rolling PnL vs FG index
    ├── scatter_leverage_fg.png           ← FG value vs leverage scatter
    ├── heatmap_coin_sentiment.png        ← win rate by coin × sentiment
    ├── feature_importance.png            ← Random Forest feature importance
    ├── confusion_matrix.png              ← model confusion matrix
    ├── elbow_plot.png                    ← KMeans elbow curve
    └── trader_clusters_pca.png           ← PCA cluster visualization
```


## Setup

### 1. Clone the repository
```bash
git clone https://github.com/shreyabisht08/PrimeTrade-Assignment.git
cd primetrade-assignment
```

### 2. Install Python 3.11
Download from: https://python.org/downloads/release/python-3119  
During install, check **"Add Python to PATH"**

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Place the CSV files
Put both CSV files in the root project folder:
```
fear_greed_index.csv
historical_data.csv
```

### 5. Create outputs folder
```bash
mkdir outputs
```

---

## How to Run

### Run the notebook
Open `notebook.ipynb` in VS Code and press **Run All** (`Ctrl+F9`)


### Run the dashboard
```bash
streamlit run dashboard.py
```

## Notebook Structure

| Cell | Section | What it does |
|------|---------|--------------|
| 1 | Imports | pandas, numpy, matplotlib, seaborn, scipy |
| 2 | Part A | Load & inspect both datasets |
| 3 | Part A | Fix timestamps (Timestamp IST column) |
| 4–7 | Part A | Engineer metrics, merge datasets |
| 8 | Part B – Q1 | Fear vs Greed PnL, win rate, drawdown |
| 9–10 | Part B – Q2 | Behavior charts + correlation table |
| 11–17 | Part B – Q3/Q4 | Trader segmentation + insight charts |
| 18–20 | Part B – Q4 | Time series, scatter, coin heatmap |
| 21 | Part C | Strategy rules (markdown) |
| 22–25 | Bonus | Predictive model (Random Forest) |
| 26–29 | Bonus | KMeans clustering + PCA archetypes |
| 30 | Export | Save CSVs for dashboard |


## Requirements

```
pandas
numpy
matplotlib
seaborn
scipy
scikit-learn
streamlit
plotly
statsmodels
jupyter
```
