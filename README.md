# Indian IT Stock Price Analysis
## TCS | Infosys | Wipro — Daily Stock Data (2022–2024)
- **Name:**[Pranav Jain]
- **Roll No:** [35314702024]
- **Date:** [07/05/2026]
- **Topic:** Daily Stock Price Analysis & Visualization
- **Class:** BCA 4th Semester

---

## Project Objective
Analyze daily stock price movements of three major Indian IT companies — TCS, Infosys, and Wipro — over January 2022 to December 2024. The project computes technical indicators, compares performance, and identifies trends, volatility patterns, and trading signals.

---

## Dataset Description
- **Source:** Synthetic data generated using Geometric Brownian Motion (GBM), calibrated to realistic NSE price levels
- **Rows:** 748 trading days per company (2,244 total)
- **Columns:** Date, Open, High, Low, Close, Volume, Ticker
- **Time Period:** Jan 2022 – Dec 2024

---

## Key Findings
- **Infosys** delivered the highest total return (~81%), followed by TCS (+22%) and Wipro (–5%)
- **Wipro** had the highest risk (annualised volatility ~30%), TCS was the most stable (~23%)
- Low inter-stock correlation means all three together offer portfolio diversification
- RSI and Bollinger Band signals provided actionable buy/sell indicators throughout the period
- Volume spikes were reliable leading indicators of large price moves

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
│   └── Stock_Price_Analysis.ipynb     ← Main analysis notebook
│
├── scripts/
│   ├── generate_data.py               ← Synthetic data generator (GBM)
│   ├── analysis.py                    ← Full analysis + all plots
│   └── build_notebook.py             ← Notebook builder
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
Install: `pip install pandas numpy matplotlib seaborn scipy`

---

## Plots Included (10 total)

| # | Plot | Type | Purpose |
|---|------|------|---------|
| 1 | Closing Price Trend | Line | Raw price over 3 years |
| 2 | Normalised Performance | Line | Fair comparison (Base=100) |
| 3 | Moving Averages | Line (3-panel) | MA-20, MA-50, MA-200 |
| 4 | Returns Distribution | Histogram+KDE | Statistical return shape |
| 5 | Rolling Volatility | Line | 20-day risk measure |
| 6 | Bollinger Bands | Line+Fill | Volatility channel |
| 7 | Volume Analysis | Bar | Up/down volume pattern |
| 8 | Correlation | Heatmap+Scatter | Inter-stock relationship |
| 9 | Monthly Returns Heatmap | Heatmap | Seasonal patterns |
| 10 | RSI | Line (3-panel) | Overbought/Oversold signals |
