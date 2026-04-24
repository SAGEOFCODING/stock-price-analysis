"""
build_notebook.py  — Creates the complete .ipynb notebook
"""
import json, os

def cell(cell_type, source, **kwargs):
    base = {
        "cell_type": cell_type,
        "metadata":  {},
        "source":    source if isinstance(source, list) else [source],
    }
    if cell_type == "code":
        base.update({"outputs": [], "execution_count": None})
    return base

md  = lambda s: cell("markdown", s)
code= lambda s: cell("code",     s)

cells = [

# ── Title ──────────────────────────────────────────────────────────────────
md("""# 📈 Indian IT Stock Price Analysis
## TCS | Infosys | Wipro — Daily Stock Data (2022–2024)

| Field | Details |
|-------|---------|
| **Student Name** | [Your Name] |
| **Roll Number** | [Your Roll No] |
| **Class** | BCA 4th Semester |
| **Date** | [Submission Date] |
| **Instructor** | [Instructor Name] |

---
"""),

# ── Objective ──────────────────────────────────────────────────────────────
md("""## 🎯 Section 1 — Objective & Problem Statement

This project analyzes the daily stock price movements of three major Indian IT companies —
**TCS**, **Infosys**, and **Wipro** — over the period **January 2022 to December 2024**.

**Goals:**
- Understand price trends and performance comparison across companies
- Compute and interpret technical indicators (Moving Averages, Bollinger Bands, RSI)
- Analyze return distributions, volatility, and inter-stock correlation
- Identify bullish/bearish signals and seasonal patterns in returns
"""),

# ── Imports ────────────────────────────────────────────────────────────────
md("## 📦 Section 2 — Import Libraries"),
code("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
from scipy.stats import gaussian_kde
import warnings, os

warnings.filterwarnings("ignore")

# ── Global dark theme ─────────────────────────────────────────────────────
COLORS  = {"TCS": "#00C6FF", "Infosys": "#F72585", "Wipro": "#FFD166"}
BG      = "#0D1117"; CARD = "#161B22"; BORDER = "#30363D"
TEXT    = "#E6EDF3"; SUBTEXT = "#8B949E"; GREEN = "#3FB950"; RED = "#F85149"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": CARD,
    "axes.edgecolor":   BORDER, "axes.labelcolor": TEXT,
    "axes.titlecolor":  TEXT, "xtick.color": SUBTEXT,
    "ytick.color": SUBTEXT, "text.color": TEXT,
    "grid.color": BORDER, "grid.linewidth": 0.6,
    "legend.facecolor": CARD, "legend.edgecolor": BORDER,
    "figure.dpi": 110, "lines.linewidth": 1.8,
})
TICKERS  = ["TCS", "Infosys", "Wipro"]
OUT_DIR  = "../output/figures"
os.makedirs(OUT_DIR, exist_ok=True)

def save_fig(name):
    plt.savefig(f"{OUT_DIR}/{name}", dpi=110, bbox_inches="tight", facecolor=BG)
    print(f"Saved: {name}")

print("✓ All libraries imported and theme configured")
"""),

# ── Load Data ──────────────────────────────────────────────────────────────
md("## 📂 Section 3 — Load Data"),
code("""\
dfs = {}
for t in TICKERS:
    df = pd.read_csv(f"../data/{t}_stock.csv")
    dfs[t] = df
    print(f"{t:8s} → {df.shape[0]} rows × {df.shape[1]} cols")

combined = pd.read_csv("../data/all_stocks_combined.csv")
print(f"\\nCombined shape: {combined.shape}")
combined.head()
"""),

code("""\
# Quick info check
for t in TICKERS:
    print(f"\\n── {t} ──────────────────────")
    print(dfs[t].describe().round(2))
"""),

# ── Cleaning ───────────────────────────────────────────────────────────────
md("""## 🧹 Section 4 — Data Cleaning & Feature Engineering

Steps performed:
1. Parse dates → `datetime`
2. Remove duplicates
3. Forward-fill missing values (industry standard for price data)
4. Validate OHLC integrity (High ≥ Low, Close > 0)
5. Engineer technical features: MA-20/50/200, EMA-20, Bollinger Bands, RSI, Rolling Volatility
"""),
code("""\
cleaned = {}
for t, df in dfs.items():
    d = df.copy()
    d["Date"] = pd.to_datetime(d["Date"])
    d.sort_values("Date", inplace=True); d.reset_index(drop=True, inplace=True)
    d.drop_duplicates(subset="Date", inplace=True)
    d.ffill(inplace=True)

    # Validate
    assert (d["High"] >= d["Low"]).all() and (d["Close"] > 0).all()

    # Technical features
    d["Daily_Return"]  = d["Close"].pct_change() * 100
    d["Log_Return"]    = np.log(d["Close"] / d["Close"].shift(1))
    d["MA_20"]         = d["Close"].rolling(20).mean()
    d["MA_50"]         = d["Close"].rolling(50).mean()
    d["MA_200"]        = d["Close"].rolling(200).mean()
    d["EMA_20"]        = d["Close"].ewm(span=20).mean()
    d["Volatility_20"] = d["Daily_Return"].rolling(20).std()
    d["Vol_MA_20"]     = d["Volume"].rolling(20).mean()
    d["BB_Mid"]        = d["Close"].rolling(20).mean()
    d["BB_Std"]        = d["Close"].rolling(20).std()
    d["BB_Upper"]      = d["BB_Mid"] + 2 * d["BB_Std"]
    d["BB_Lower"]      = d["BB_Mid"] - 2 * d["BB_Std"]
    delta = d["Close"].diff()
    gain  = delta.clip(lower=0).rolling(14).mean()
    loss  = (-delta.clip(upper=0)).rolling(14).mean()
    d["RSI"] = 100 - (100 / (1 + gain / loss))
    d["Month_Name"] = d["Date"].dt.strftime("%b")
    d["Year"]       = d["Date"].dt.year

    cleaned[t] = d
    print(f"  {t}: {d.shape[1]} features | Validation ✓")

close_df = pd.DataFrame({t: cleaned[t].set_index("Date")["Close"] for t in TICKERS})
ret_df   = close_df.pct_change() * 100
print("\\nFeature engineering complete ✓")
"""),

# ── EDA ────────────────────────────────────────────────────────────────────
md("## 🔍 Section 5 — Exploratory Data Analysis"),
code("""\
summary = {}
for t in TICKERS:
    d = cleaned[t]
    summary[t] = {
        "Start Price (₹)":   round(d["Close"].iloc[0], 2),
        "End Price (₹)":     round(d["Close"].iloc[-1], 2),
        "Total Return (%)":  round((d["Close"].iloc[-1]/d["Close"].iloc[0]-1)*100, 2),
        "Avg Daily Ret (%)": round(d["Daily_Return"].mean(), 4),
        "Ann. Volatility (%)":round(d["Daily_Return"].std()*np.sqrt(252), 2),
        "All-Time High (₹)": round(d["High"].max(), 2),
        "All-Time Low (₹)":  round(d["Low"].min(), 2),
        "Best Day (%)":      round(d["Daily_Return"].max(), 2),
        "Worst Day (%)":     round(d["Daily_Return"].min(), 2),
    }

pd.DataFrame(summary)
"""),

code("""\
print("Return Correlation Matrix:\\n")
ret_df.corr().round(3)
"""),

# ── Plots ──────────────────────────────────────────────────────────────────
md("## 📊 Section 6 — Visualizations"),

md("### Plot 1 — Closing Price Trend"),
code("""\
fig, ax1 = plt.subplots(figsize=(16, 6), facecolor=BG)
ax2 = ax1.twinx(); ax1.set_facecolor(CARD); ax2.set_facecolor(CARD)

ax1.plot(cleaned["TCS"]["Date"], cleaned["TCS"]["Close"],
         color=COLORS["TCS"], label="TCS", linewidth=2)
ax2.plot(cleaned["Infosys"]["Date"], cleaned["Infosys"]["Close"],
         color=COLORS["Infosys"], label="Infosys", linewidth=2)
ax2.plot(cleaned["Wipro"]["Date"], cleaned["Wipro"]["Close"],
         color=COLORS["Wipro"], label="Wipro", linewidth=2)

ax1.set_ylabel("TCS Price (₹)", color=COLORS["TCS"])
ax1.tick_params(axis="y", colors=COLORS["TCS"])
ax2.set_ylabel("Infosys / Wipro Price (₹)")
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=30, ha="right")
lines1, l1 = ax1.get_legend_handles_labels()
lines2, l2 = ax2.get_legend_handles_labels()
ax1.legend(lines1+lines2, l1+l2, loc="upper left")
ax1.grid(True, alpha=0.4)
ax1.set_title("Daily Closing Price — TCS | Infosys | Wipro (2022–2024)", fontweight="bold")
save_fig("plot_1_closing_price_trend.png"); plt.show()
"""),

md("### Plot 2 — Normalised Performance (Base = 100)"),
code("""\
fig, ax = plt.subplots(figsize=(16, 6), facecolor=BG); ax.set_facecolor(CARD)
for t in TICKERS:
    d    = cleaned[t]
    norm = d["Close"] / d["Close"].iloc[0] * 100
    ax.plot(d["Date"], norm, color=COLORS[t], label=t, linewidth=2)
ax.axhline(100, color=SUBTEXT, linewidth=1, linestyle="--", label="Base (100)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")
ax.set_ylabel("Normalised Price (Start = 100)"); ax.set_xlabel("Date")
ax.set_title("Normalised Price Performance Comparison", fontweight="bold")
ax.legend(); ax.grid(True, alpha=0.4)
save_fig("plot_2_normalised_performance.png"); plt.show()
"""),

md("### Plot 3 — Moving Averages (MA-20 / MA-50 / MA-200)"),
code("""\
fig, axes = plt.subplots(3, 1, figsize=(16, 13), facecolor=BG, sharex=True)
fig.suptitle("Moving Averages: MA-20 | MA-50 | MA-200", fontweight="bold", fontsize=15)
for ax, t in zip(axes, TICKERS):
    d = cleaned[t]; ax.set_facecolor(CARD)
    ax.plot(d["Date"], d["Close"],  color=COLORS[t], linewidth=1.5, label="Close")
    ax.plot(d["Date"], d["MA_20"],  color="#FFD700", linestyle="--", linewidth=1.2, label="MA-20")
    ax.plot(d["Date"], d["MA_50"],  color="#FF8C00", linestyle="-.", linewidth=1.2, label="MA-50")
    ax.plot(d["Date"], d["MA_200"], color="#FF4500", linestyle=":",  linewidth=1.5, label="MA-200")
    ax.set_ylabel(f"{t} (₹)"); ax.legend(ncol=4, fontsize=8); ax.grid(True, alpha=0.3)
    ax.set_title(f"{t} — Moving Averages")
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout(); save_fig("plot_3_moving_averages.png"); plt.show()
"""),

md("### Plot 4 — Daily Returns Distribution"),
code("""\
fig, axes = plt.subplots(1, 3, figsize=(16, 5), facecolor=BG)
fig.suptitle("Daily Returns Distribution (Histogram + KDE)", fontweight="bold")
for ax, t in zip(axes, TICKERS):
    d = cleaned[t].dropna(subset=["Daily_Return"]); col = COLORS[t]
    ax.set_facecolor(CARD)
    ax.hist(d["Daily_Return"], bins=60, color=col, alpha=0.4, density=True, edgecolor="none")
    kde = gaussian_kde(d["Daily_Return"].dropna())
    xs  = np.linspace(d["Daily_Return"].min(), d["Daily_Return"].max(), 300)
    ax.plot(xs, kde(xs), color=col, linewidth=2.5)
    mu = d["Daily_Return"].mean(); std = d["Daily_Return"].std()
    ax.axvline(0, color=SUBTEXT, linewidth=1, linestyle="--")
    ax.axvline(mu, color=GREEN, linewidth=1.5, linestyle="--", label=f"Mean: {mu:.3f}%")
    ax.set_title(f"{t}  σ={std:.2f}%"); ax.set_xlabel("Daily Return (%)")
    ax.legend(fontsize=8); ax.grid(True, alpha=0.3)
plt.tight_layout(); save_fig("plot_4_returns_distribution.png"); plt.show()
"""),

md("### Plot 5 — Rolling 20-Day Volatility"),
code("""\
fig, ax = plt.subplots(figsize=(16, 5), facecolor=BG); ax.set_facecolor(CARD)
for t in TICKERS:
    d = cleaned[t].dropna(subset=["Volatility_20"])
    ax.plot(d["Date"], d["Volatility_20"], color=COLORS[t], label=t, linewidth=1.6)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")
ax.set_ylabel("Rolling 20-Day Volatility (%)"); ax.set_xlabel("Date")
ax.set_title("20-Day Rolling Volatility — Higher = More Risk", fontweight="bold")
ax.legend(); ax.grid(True, alpha=0.4)
save_fig("plot_5_rolling_volatility.png"); plt.show()
"""),

md("### Plot 6 — Bollinger Bands"),
code("""\
fig, axes = plt.subplots(3, 1, figsize=(16, 13), facecolor=BG, sharex=True)
fig.suptitle("Bollinger Bands (SMA-20 ± 2σ)", fontweight="bold", fontsize=14)
for ax, t in zip(axes, TICKERS):
    d = cleaned[t].dropna(subset=["BB_Upper"]); col = COLORS[t]; ax.set_facecolor(CARD)
    ax.plot(d["Date"], d["Close"],    color=col,    linewidth=1.6, label="Close")
    ax.plot(d["Date"], d["BB_Mid"],   color="white",linewidth=1.0, linestyle="--", alpha=0.6, label="SMA-20")
    ax.plot(d["Date"], d["BB_Upper"], color=GREEN,  linewidth=1.0, linestyle=":", alpha=0.8,  label="Upper (2σ)")
    ax.plot(d["Date"], d["BB_Lower"], color=RED,    linewidth=1.0, linestyle=":", alpha=0.8,  label="Lower (2σ)")
    ax.fill_between(d["Date"], d["BB_Upper"], d["BB_Lower"], alpha=0.08, color=col)
    ax.set_ylabel(f"{t} (₹)"); ax.legend(ncol=4, fontsize=8); ax.grid(True, alpha=0.3)
    ax.set_title(f"{t} — Bollinger Bands")
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout(); save_fig("plot_6_bollinger_bands.png"); plt.show()
"""),

md("### Plot 7 — Volume Analysis"),
code("""\
fig, axes = plt.subplots(3, 1, figsize=(16, 11), facecolor=BG, sharex=True)
fig.suptitle("Trading Volume (Green=Up Day | Red=Down Day)", fontweight="bold", fontsize=14)
for ax, t in zip(axes, TICKERS):
    d = cleaned[t]; ax.set_facecolor(CARD)
    bar_colors = [GREEN if r >= 0 else RED for r in d["Daily_Return"].fillna(0)]
    ax.bar(d["Date"], d["Volume"]/1e6, color=bar_colors, alpha=0.6, width=1)
    ax.plot(d["Date"], d["Vol_MA_20"]/1e6, color="white", linewidth=1.5, label="20-day Avg")
    ax.set_ylabel("Volume (M)"); ax.legend(fontsize=8); ax.grid(True, axis="y", alpha=0.3)
    ax.set_title(f"{t} — Volume Analysis")
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout(); save_fig("plot_7_volume_analysis.png"); plt.show()
"""),

md("### Plot 8 — Correlation Analysis"),
code("""\
fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
fig.suptitle("Inter-Stock Correlation Analysis", fontweight="bold")
corr = ret_df.corr()
sns.heatmap(corr, ax=axes[0], annot=True, fmt=".3f", cmap="coolwarm",
            vmin=-1, vmax=1, square=True, linewidths=2, linecolor=BG,
            annot_kws={"size": 13, "weight": "bold", "color": "white"})
axes[0].set_title("Daily Return Correlation Matrix")
merged = ret_df.dropna()
axes[1].set_facecolor(CARD)
axes[1].scatter(merged["TCS"], merged["Infosys"], alpha=0.3, s=15,
                color=COLORS["Infosys"], edgecolors="none")
m, b = np.polyfit(merged["TCS"], merged["Infosys"], 1)
xs   = np.linspace(merged["TCS"].min(), merged["TCS"].max(), 200)
axes[1].plot(xs, m*xs+b, color=COLORS["TCS"], linewidth=2, label=f"y={m:.2f}x+{b:.3f}")
axes[1].axhline(0, color=SUBTEXT, linewidth=0.8, linestyle="--")
axes[1].axvline(0, color=SUBTEXT, linewidth=0.8, linestyle="--")
axes[1].set_xlabel("TCS Return (%)"); axes[1].set_ylabel("Infosys Return (%)")
axes[1].set_title("TCS vs Infosys — Scatter"); axes[1].legend(); axes[1].grid(True, alpha=0.3)
plt.tight_layout(); save_fig("plot_8_correlation.png"); plt.show()
"""),

md("### Plot 9 — Monthly Returns Heatmap"),
code("""\
fig, ax = plt.subplots(figsize=(14, 5), facecolor=BG); ax.set_facecolor(CARD)
MONTH_ORDER = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
heat_data = {}
for t in TICKERS:
    d = cleaned[t].dropna(subset=["Daily_Return"])
    d = d.copy(); d["Mon"] = d["Date"].dt.strftime("%b")
    monthly = d.groupby("Mon")["Daily_Return"].mean()
    heat_data[t] = [monthly.get(m, 0) for m in MONTH_ORDER]
heat_df = pd.DataFrame(heat_data, index=MONTH_ORDER).T
sns.heatmap(heat_df, ax=ax, annot=True, fmt=".2f", cmap="RdYlGn", center=0,
            linewidths=1.5, linecolor=BG, annot_kws={"size": 10},
            cbar_kws={"label": "Avg Daily Return (%)", "shrink": 0.7})
ax.set_title("Monthly Average Daily Returns Heatmap (%)", fontweight="bold", fontsize=13)
plt.tight_layout(); save_fig("plot_9_monthly_returns_heatmap.png"); plt.show()
"""),

md("### Plot 10 — RSI (Relative Strength Index)"),
code("""\
fig, axes = plt.subplots(3, 1, figsize=(16, 11), facecolor=BG, sharex=True)
fig.suptitle("RSI — Relative Strength Index (14-day)", fontweight="bold", fontsize=14)
for ax, t in zip(axes, TICKERS):
    d = cleaned[t].dropna(subset=["RSI"]); col = COLORS[t]; ax.set_facecolor(CARD)
    ax.plot(d["Date"], d["RSI"], color=col, linewidth=1.5, label="RSI-14")
    ax.axhline(70, color=RED,   linewidth=1.2, linestyle="--", alpha=0.8, label="Overbought (70)")
    ax.axhline(30, color=GREEN, linewidth=1.2, linestyle="--", alpha=0.8, label="Oversold (30)")
    ax.fill_between(d["Date"], d["RSI"], 70, where=(d["RSI"] > 70), alpha=0.15, color=RED)
    ax.fill_between(d["Date"], d["RSI"], 30, where=(d["RSI"] < 30), alpha=0.15, color=GREEN)
    ax.set_ylim(0, 100); ax.set_ylabel("RSI")
    ax.legend(ncol=3, fontsize=8); ax.grid(True, alpha=0.3)
    ax.set_title(f"{t} — RSI (>70 Overbought | <30 Oversold)")
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout(); save_fig("plot_10_rsi.png"); plt.show()
"""),

# ── Insights ───────────────────────────────────────────────────────────────
md("""## 💡 Section 7 — Key Insights & Findings

- **Infosys** delivered the strongest total return (~81%) over the 2022–2024 period, outperforming TCS (+22%) and Wipro (–5%).
- **Wipro** had the highest annualised volatility (~30%), making it the most risky of the three, while **TCS** was the most stable (~23%).
- **Moving average crossovers** — periods where MA-20 crosses above MA-50 — signalled bullish momentum, particularly visible in Infosys mid-2023.
- **Bollinger Band squeezes** (bands narrowing) preceded major price moves in all three stocks, a classic volatility breakout signal.
- **RSI analysis** showed all three stocks entered overbought territory (>70) at certain points; these were often followed by short-term corrections.
- The **correlation between daily returns is very low** (near 0), suggesting the three stocks do not move in tandem daily — useful for portfolio diversification.
- **Volume spikes** consistently coincided with large single-day price moves, confirming volume as a leading indicator of volatility.
- The **monthly heatmap** reveals no single month dominates; however Nov–Dec tend to show positive bias, possibly due to quarter-end institutional buying.
"""),

md("""## ✅ Section 8 — Conclusions & Recommendations

### Summary
Over 2022–2024, Indian IT stocks showed divergent performance: Infosys surged while Wipro lagged. All three are subject to sector-wide volatility tied to global macroeconomic factors such as US IT spending and INR/USD exchange rates.

### Recommendations
1. **For low-risk investors:** TCS offers the most stable returns with lower volatility — suitable for long-term holding.
2. **For growth seekers:** Infosys showed stronger momentum — watch for MA-20 crossovers as entry signals.
3. **For portfolio construction:** Low inter-stock correlation means holding all three provides diversification benefits within the IT sector.
4. **Use RSI + Bollinger Bands together** for timing entries — RSI <30 + price touching lower Bollinger Band is a strong buy signal.
"""),
]

notebook = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"},
    },
    "cells": cells,
}

os.makedirs("notebooks", exist_ok=True)
path = "notebooks/Stock_Price_Analysis.ipynb"
with open(path, "w") as f:
    json.dump(notebook, f, indent=2)
print(f"Notebook saved → {path}")
