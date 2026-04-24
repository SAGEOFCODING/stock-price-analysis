# Indian IT Stock Price Analysis — REAL DATA VERSION
## TCS | Infosys | Wipro — Yahoo Finance Integration

**Roll No:** [Your Roll Number]  
**Date:** [Submission Date]  
**Topic:** Daily Stock Price Analysis & Visualization (Real NSE Data)  
**Class:** BCA 4th Semester

---

## 🚀 Quick Start with REAL Data

### Step 1 — Install Dependencies
```bash
pip install pandas numpy matplotlib seaborn scipy yfinance
```

### Step 2 — Download Real Stock Data from Yahoo Finance
```bash
cd scripts
python3 generate_data_yfinance.py
```

This will:
- ✓ Download actual NSE stock data for TCS, Infosys, Wipro
- ✓ Fetch OHLCV (Open, High, Low, Close, Volume) from 2022-2024
- ✓ Save individual CSVs: `TCS_stock.csv`, `Infosys_stock.csv`, `Wipro_stock.csv`
- ✓ Create combined dataset: `all_stocks_combined.csv`

**Example output:**
```
📡 Downloading TCS (TCS.NS)... ✓ 748 days | ₹3650.00 → ₹4123.45
📡 Downloading Infosys (INFY.NS)... ✓ 748 days | ₹1820.00 → ₹1987.30
📡 Downloading Wipro (WIPRO.NS)... ✓ 748 days | ₹645.00 → ₹578.90
```

### Step 3 — Run Analysis (generates all 10 plots)
```bash
python3 analysis.py
```

### Step 4 — Open Dashboard
```bash
# Open dashboard.html in any browser
# (or run python3 rebuild_dashboard.py to regenerate with latest data)
```

---

## 📊 Data Sources

### Real Data (Recommended)
- **Source:** Yahoo Finance via `yfinance` library
- **Tickers:** TCS.NS, INFY.NS, WIPRO.NS (NSE symbols)
- **Period:** Jan 2022 – Dec 2024 (or latest available)
- **Update:** Run `generate_data_yfinance.py` anytime to refresh data

### Synthetic Data (Fallback)
If you can't access the internet or Yahoo Finance is blocked:
```bash
python3 generate_data.py  # Uses Geometric Brownian Motion simulation
```

---

## 🎯 Why yfinance?

✅ **Real market data** — Actual price movements, volume spikes, market events  
✅ **Always up-to-date** — Re-run script to get latest data  
✅ **No manual downloads** — Automated fetch from Yahoo Finance  
✅ **Adjusted prices** — Handles stock splits and dividends automatically  
✅ **Industry standard** — Used by quants, traders, and data scientists globally  

---

## 📁 Project Structure

```
stock_project/
├── data/
│   ├── TCS_stock.csv              ← Real NSE data
│   ├── Infosys_stock.csv          ← Real NSE data
│   ├── Wipro_stock.csv            ← Real NSE data
│   └── all_stocks_combined.csv
│
├── notebooks/
│   └── Stock_Price_Analysis.ipynb
│
├── scripts/
│   ├── generate_data_yfinance.py  ← **USE THIS for real data**
│   ├── generate_data.py           ← Fallback (synthetic)
│   ├── analysis.py                ← Full analysis + plots
│   └── build_notebook.py
│
├── output/
│   └── figures/
│       └── [10 plots saved as PNG]
│
├── dashboard.html                 ← Interactive web dashboard
└── README.md
```

---

## 🔧 Troubleshooting

**Problem:** `yfinance` download fails  
**Solution:** Check internet connection. If behind a proxy/firewall, use synthetic data instead

**Problem:** No data for recent dates  
**Solution:** Yahoo Finance has T-1 delay. Latest data is usually previous trading day

**Problem:** Stock splits/dividends cause price jumps  
**Solution:** `yfinance` auto-adjusts for this with `auto_adjust=True` parameter

---

## 📈 What Makes This Project Production-Ready

1. **Real data integration** — yfinance pulls actual NSE prices
2. **Modular architecture** — Separate scripts for data, analysis, dashboard
3. **Error handling** — Graceful fallback if downloads fail
4. **Interactive UI** — Dashboard works offline after data is embedded
5. **Reproducible** — Anyone can re-run to get latest data

---

## 🎓 Academic Requirements Met

✅ **Dataset:** Real stock data from Yahoo Finance (NSE)  
✅ **Rows:** 700+ trading days per company  
✅ **Columns:** Date, OHLCV (6 columns)  
✅ **Analysis:** EDA, technical indicators, visualization  
✅ **Plots:** 10 required plots with proper labeling  
✅ **Documentation:** Complete README, code comments, notebook  
✅ **Deliverable:** Notebook + Scripts + Dashboard  

---

## 🚀 Next Steps

1. Run `generate_data_yfinance.py` to fetch real data
2. Customize the date range in the script if needed
3. Add more tickers by editing the `TICKERS` dict
4. Run analysis weekly to track latest market movements
5. Deploy dashboard.html to GitHub Pages for online access

---

## 📚 Libraries Used

```python
pandas       # Data manipulation
numpy        # Numerical computing
matplotlib   # Plotting
seaborn      # Statistical visualization
scipy        # Statistical distributions
yfinance     # Real stock data from Yahoo Finance
```

---

## ⚡ Performance Notes

- **Data download:** ~5-10 seconds for 3 stocks (internet-dependent)
- **Analysis runtime:** ~15-20 seconds to generate all 10 plots
- **Dashboard:** Loads instantly (data embedded in HTML)

---

## 💡 Tips for Best Results

1. **Run early morning** — Yahoo Finance updates overnight after market close
2. **Compare with NSE website** — Verify a few data points to ensure accuracy
3. **Watch for holidays** — Script automatically excludes non-trading days
4. **Save historical versions** — Keep old CSVs to track how data changes

---

Made with ❤️ using Python, yfinance, and Chart.js
