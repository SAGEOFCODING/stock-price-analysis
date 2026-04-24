"""
generate_data_yfinance.py
──────────────────────────────────────────────────────────────────────────────
Fetches REAL historical stock data for TCS, Infosys, Wipro from Yahoo Finance
Uses NSE ticker symbols and downloads actual OHLCV data from 2022-2024
──────────────────────────────────────────────────────────────────────────────
"""

import pandas as pd
import yfinance as yf
from datetime import datetime
import os

# ── NSE Ticker Mapping ─────────────────────────────────────────────────────
TICKERS = {
    "TCS":     "TCS.NS",       # Tata Consultancy Services (NSE)
    "Infosys": "INFY.NS",      # Infosys (NSE)
    "Wipro":   "WIPRO.NS",     # Wipro (NSE)
}

START_DATE = "2022-01-01"
END_DATE   = "2024-12-31"

print("╔" + "═"*70 + "╗")
print("║  Fetching REAL Stock Data from Yahoo Finance (NSE)              ║")
print("╚" + "═"*70 + "╝\n")

os.makedirs("data", exist_ok=True)

all_dfs = []

for name, ticker in TICKERS.items():
    print(f"📡 Downloading {name} ({ticker})...", end=" ")
    
    try:
        # Download data from Yahoo Finance
        df = yf.download(
            ticker,
            start=START_DATE,
            end=END_DATE,
            progress=False,
            auto_adjust=True  # Adjusts for splits and dividends
        )
        
        if df.empty:
            print(f"❌ No data available")
            continue
        
        # Reset index to get Date as column
        df.reset_index(inplace=True)
        
        # Rename columns to match our schema
        df.rename(columns={
            "Open":   "Open",
            "High":   "High",
            "Low":    "Low",
            "Close":  "Close",
            "Volume": "Volume",
        }, inplace=True)
        
        # Keep only required columns
        df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
        
        # Add ticker column
        df["Ticker"] = name
        
        # Format date
        df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
        
        # Round prices to 2 decimals
        for col in ["Open", "High", "Low", "Close"]:
            df[col] = df[col].round(2)
        
        # Convert volume to int
        df["Volume"] = df["Volume"].astype(int)
        
        # Save individual CSV
        filepath = f"../data/{name}_stock.csv"
        df.to_csv(filepath, index=False)
        
        all_dfs.append(df)
        
        print(f"✓ {len(df)} trading days | ₹{df['Close'].iloc[0]:.2f} → ₹{df['Close'].iloc[-1]:.2f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        continue

# ── Save combined dataset ───────────────────────────────────────────────────
if all_dfs:
    combined = pd.concat(all_dfs, ignore_index=True)
    combined.to_csv("../data/all_stocks_combined.csv", index=False)
    print(f"\n✓ Combined dataset saved: {combined.shape[0]} rows × {combined.shape[1]} cols")
    print(f"  Location: ../data/all_stocks_combined.csv")
    
    print(f"\n{'─'*72}")
    print("  SUMMARY")
    print(f"{'─'*72}")
    for name in TICKERS.keys():
        if name in [d["Ticker"].iloc[0] for d in all_dfs]:
            df = [d for d in all_dfs if d["Ticker"].iloc[0] == name][0]
            total_ret = (df["Close"].iloc[-1] / df["Close"].iloc[0] - 1) * 100
            print(f"  {name:8s} | Days: {len(df):3d} | "
                  f"Start: ₹{df['Close'].iloc[0]:8.2f} | "
                  f"End: ₹{df['Close'].iloc[-1]:8.2f} | "
                  f"Return: {total_ret:+6.2f}%")
    
    print(f"\n✓ Data download complete!")
    print(f"  Now run: python3 analysis.py")
    
else:
    print("\n❌ No data was downloaded. Check your internet connection.")
    print("   If you're in a restricted environment, use the synthetic data generator instead:")
    print("   python3 generate_data.py")