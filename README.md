# Indian IT Stock Price Analysis
=======
## TCS | Infosys | Wipro — Daily Stock Data (Apr 2022 – Mar 2025)
- **Name:**[Pranav Jain]
**Roll No:** [35314702024]  
**Date:** [07/05/2026]  
**Topic:** Daily Stock Price Analysis & Visualization  
**Class:** BCA 4th Semester  
>>>>>>> 6060896 (Initial commit)

---

## Project Objective
Analyze daily stock price movements of three major Indian IT companies — TCS, Infosys, and Wipro — over **April 2022 to March 2025**. The project computes technical indicators, compares performance, and identifies trends, volatility patterns, and trading signals.

---

## Dataset Description
- **Source:** Synthetic data generated using Geometric Brownian Motion (GBM), calibrated to realistic NSE price levels  
- **Rows:** ~740–760 trading days per company (~2,200+ total, depends on holidays)  
- **Columns:** Date, Open, High, Low, Close, Volume, Ticker  
- **Time Period:** Apr 2022 – Mar 2025  

---

## Key Findings
- **Infosys** showed the strongest overall performance during the **Apr 2022 – Mar 2025** period  
- **Wipro** exhibited higher volatility, while **TCS** remained comparatively stable  
- Low inter-stock correlation suggests diversification benefits within the IT sector  
- RSI and Bollinger Bands provided useful signals for identifying short-term opportunities  
- Volume spikes aligned with significant price movements  

---

## Project Structure
```
stock_project/
├── data/
│   ├── TCS_stock.csv
│   ├── Infosys_stock.csv
│   ├── Wipro_stock.csv
│   └── all_stocks_combined.csv
│
├── notebooks/
│   └── Stock_Price_Analysis.ipynb
│
├── scripts/
│   ├── generate_data.py
│   ├── analysis.py
│   └── build_notebook.py
│
├── output/
│   └── figures/
│       ├── plot_1_closing_price_trend.png
│       ├── plot_2_normalised_performance.png
│       ├── plot_3_moving_averages.png
│       ├── plot_4_returns_distribution.png
│       ├── plot_5_rolling_volatility.png
│       ├── plot_6_bollinger_bands.png
│       ├── plot_7_volume_analysis.png
│       ├── plot_8_correlation.png
│       ├── plot_9_monthly_returns_heatmap.png
│       └── plot_10_rsi.png
│
└── README.md
```

---

## How to Run

### Step 1 — Generate Data
```bash
cd scripts
python3 generate_data.py
```

### Step 2 — Run Full Analysis (saves all plots)
```bash
python3 analysis.py
```

### Step 3 — Open the Notebook
```bash
cd ../notebooks
jupyter notebook Stock_Price_Analysis.ipynb
```

---

## Libraries Required
```
pandas, numpy, matplotlib, seaborn, scipy
```
Install:
```
pip install pandas numpy matplotlib seaborn scipy
```

---

## Plots Included (10 total)

| # | Plot | Type | Purpose |
|---|------|------|---------|
| 1 | Closing Price Trend | Line | Raw price movement |
| 2 | Normalised Performance | Line | Relative comparison (Base=100) |
| 3 | Moving Averages | Line | MA-20, MA-50, MA-200 |
| 4 | Returns Distribution | Histogram + KDE | Distribution of returns |
| 5 | Rolling Volatility | Line | 20-day volatility |
| 6 | Bollinger Bands | Line + Fill | Volatility bands |
| 7 | Volume Analysis | Bar | Volume behaviour |
| 8 | Correlation | Heatmap | Relationship between stocks |
| 9 | Monthly Returns Heatmap | Heatmap | Seasonal trends |
| 10 | RSI | Line | Overbought / Oversold signals |