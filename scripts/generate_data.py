"""
generate_data.py
Generates realistic synthetic daily stock price data for TCS, Infosys, Wipro
using Geometric Brownian Motion (GBM) — the industry-standard stock simulation model.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)

# ── Parameters (calibrated to real 2022-2024 NSE values) ─────────────────────
COMPANIES = {
    "TCS": {
        "start_price": 3650.0,   # ₹ approx Jan 2022
        "mu":          0.00028,  # daily drift (~7% annual)
        "sigma":       0.0155,   # daily volatility (~24% annual)
        "avg_volume":  3_200_000,
    },
    "Infosys": {
        "start_price": 1820.0,
        "mu":          0.00022,
        "sigma":       0.0170,
        "avg_volume":  7_500_000,
    },
    "Wipro": {
        "start_price": 645.0,
        "mu":          0.00015,
        "sigma":       0.0180,
        "avg_volume":  9_800_000,
    },
}

START = datetime(2022, 4, 1)
END   = datetime(2025, 3, 31)

def business_days(start, end):
    """Return list of weekdays between start and end, excluding major Indian holidays."""
    HOLIDAYS = {
        # 2022 (Apr–Dec)
        datetime(2022,4,14), datetime(2022,4,15), datetime(2022,5,3),
        datetime(2022,8,9),  datetime(2022,8,15), datetime(2022,8,31),
        datetime(2022,10,5), datetime(2022,10,24),datetime(2022,10,26),
        datetime(2022,11,8),

        # 2023
        datetime(2023,1,26), datetime(2023,3,7),  datetime(2023,3,30),
        datetime(2023,4,4),  datetime(2023,4,7),  datetime(2023,4,14),
        datetime(2023,5,1),  datetime(2023,6,29), datetime(2023,8,15),
        datetime(2023,9,19), datetime(2023,10,2), datetime(2023,10,24),
        datetime(2023,11,14),datetime(2023,11,27),datetime(2023,12,25),

        # 2024
        datetime(2024,1,22), datetime(2024,1,26), datetime(2024,3,8),
        datetime(2024,3,25), datetime(2024,3,29), datetime(2024,4,11),
        datetime(2024,4,17), datetime(2024,5,1),  datetime(2024,6,17),
        datetime(2024,7,17), datetime(2024,8,15), datetime(2024,10,2),
        datetime(2024,11,1), datetime(2024,11,15),datetime(2024,12,25),

        # 2025 (Jan–Mar)
        datetime(2025,1,26), datetime(2025,2,26), datetime(2025,3,14),
    }
    days = []
    cur = start
    while cur <= end:
        if cur.weekday() < 5 and cur not in HOLIDAYS:
            days.append(cur)
        cur += timedelta(days=1)
    return days

def gbm_ohlcv(start_price, mu, sigma, avg_volume, dates):
    """Simulate OHLCV using Geometric Brownian Motion."""
    n    = len(dates)
    dt   = 1  # 1 trading day
    rows = []

    price = start_price
    for i, date in enumerate(dates):
        # GBM daily return
        daily_ret = np.exp((mu - 0.5 * sigma**2) * dt +
                           sigma * np.sqrt(dt) * np.random.normal())

        open_p  = round(price, 2)
        close_p = round(price * daily_ret, 2)

        # Intraday range: high/low around open-close envelope
        intraday_vol = abs(close_p - open_p) + price * sigma * 0.5
        high_p  = round(max(open_p, close_p) + abs(np.random.normal(0, intraday_vol * 0.4)), 2)
        low_p   = round(min(open_p, close_p) - abs(np.random.normal(0, intraday_vol * 0.4)), 2)
        low_p   = max(low_p, price * 0.90)  # floor at -10%

        # Volume: higher on volatile days, weekly seasonality
        vol_mult = 1 + 2.5 * abs(daily_ret - 1)  # spike on big moves
        if date.weekday() == 0: vol_mult *= 1.15  # Monday higher
        if date.weekday() == 4: vol_mult *= 1.10  # Friday higher
        volume  = max(100_000, int(np.random.lognormal(
            np.log(avg_volume * vol_mult), 0.35)))

        rows.append({
            "Date":   date.strftime("%Y-%m-%d"),
            "Open":   open_p,
            "High":   high_p,
            "Low":    low_p,
            "Close":  close_p,
            "Volume": volume,
        })
        price = close_p  # next day opens near today's close

    return pd.DataFrame(rows)

# ── Generate & save ────────────────────────────────────────────────────────────
dates = business_days(START, END)
print(f"Trading days generated: {len(dates)}")

DATA_DIR = r"C:\Users\Pranav\Desktop\ds project\Stock analysis\data"
os.makedirs(DATA_DIR, exist_ok=True)
all_dfs = []
for ticker, params in COMPANIES.items():
    df = gbm_ohlcv(params["start_price"], params["mu"],
                   params["sigma"], params["avg_volume"], dates)
    df["Ticker"] = ticker
    df.to_csv(f"{DATA_DIR}/{ticker}_stock.csv", index=False)
    all_dfs.append(df)
    print(f"  {ticker}: ₹{df['Close'].iloc[0]:.2f} → ₹{df['Close'].iloc[-1]:.2f} | {len(df)} rows")

# Combined CSV
combined = pd.concat(all_dfs, ignore_index=True)
combined.to_csv(f"{DATA_DIR}/all_stocks_combined.csv", index=False)
print(f"\nCombined dataset: {combined.shape[0]} rows × {combined.shape[1]} cols")
print("Data generation complete ✓")
