#!/usr/bin/env python3
"""
QUICK START GUIDE
═══════════════════════════════════════════════════════════════════════════

This project supports TWO data sources:

┌──────────────────────────────────────────────────────────────────────────┐
│ OPTION 1: REAL DATA (Recommended)                                       │
│ Uses yfinance to download actual NSE stock prices from Yahoo Finance    │
└──────────────────────────────────────────────────────────────────────────┘

1. Install yfinance:
   pip install yfinance

2. Run the data fetcher:
   cd scripts
   python3 generate_data_yfinance.py

3. This downloads REAL historical data for TCS, Infosys, Wipro from NSE


┌──────────────────────────────────────────────────────────────────────────┐
│ OPTION 2: SYNTHETIC DATA (Fallback)                                     │
│ Uses Geometric Brownian Motion to simulate realistic stock prices       │
└──────────────────────────────────────────────────────────────────────────┘

1. No installation needed (uses only pandas, numpy)

2. Run the synthetic generator:
   cd scripts
   python3 generate_data.py

3. Generates realistic-looking data calibrated to NSE price levels


┌──────────────────────────────────────────────────────────────────────────┐
│ After either option, run the full analysis:                             │
└──────────────────────────────────────────────────────────────────────────┘

cd scripts
python3 analysis.py

This will:
✓ Load the data (real or synthetic)
✓ Clean and engineer features
✓ Generate all 10 plots
✓ Save plots to output/figures/
✓ Display summary statistics


┌──────────────────────────────────────────────────────────────────────────┐
│ View the interactive dashboard:                                         │
└──────────────────────────────────────────────────────────────────────────┘

Simply open: dashboard.html in any web browser
(No server needed — all data embedded in the HTML file)


═══════════════════════════════════════════════════════════════════════════
COMPARISON: Real vs Synthetic Data
═══════════════════════════════════════════════════════════════════════════

┌─────────────────┬──────────────────────────┬──────────────────────────┐
│     Feature     │      REAL (yfinance)     │   SYNTHETIC (GBM)        │
├─────────────────┼──────────────────────────┼──────────────────────────┤
│ Data Source     │ Yahoo Finance (NSE)      │ Geometric Brownian Motion│
│ Accuracy        │ 100% actual market       │ Statistically realistic  │
│ Internet Needed │ YES (for download)       │ NO                       │
│ Updates         │ Re-run to get latest     │ Static simulation        │
│ Market Events   │ Real crashes, rallies    │ Smoothed randomness      │
│ Volume Patterns │ Actual trading activity  │ Correlated to volatility │
│ Use Case        │ Real analysis            │ Learning / demos         │
│ Speed           │ 5-10 sec download        │ Instant generation       │
└─────────────────┴──────────────────────────┴──────────────────────────┘

RECOMMENDATION: Use yfinance for real projects and submissions.
                Use synthetic data only if you can't access the internet.

═══════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(__doc__)
    
    import os
    print("\nCurrent directory:", os.getcwd())
    print("\nFiles in project:")
    for root, dirs, files in os.walk(".."):
        level = root.replace("..", "").count(os.sep)
        indent = " " * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = " " * 2 * (level + 1)
        for file in files[:10]:  # Limit to first 10 files per dir
            print(f"{subindent}{file}")
