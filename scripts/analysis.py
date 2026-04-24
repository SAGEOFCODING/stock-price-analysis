"""
analysis.py
───────────────────────────────────────────────────────────────────────────────
Indian IT Stocks — Daily Stock Price Analysis & Visualization
Companies : TCS | Infosys | Wipro
Period    : Jan 2022 – Dec 2024
───────────────────────────────────────────────────────────────────────────────
Sections:
  1. Imports & Theme
  2. Load & Validate Data
  3. Data Cleaning & Feature Engineering
  4. Exploratory Data Analysis (EDA)
  5. Visualizations (10 plots)
  6. Key Insights & Findings
"""

# ══════════════════════════════════════════════════════════════════════════════
# 1. IMPORTS & GLOBAL THEME
# ══════════════════════════════════════════════════════════════════════════════
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
import warnings, os

warnings.filterwarnings("ignore")

# ── Color palette ──────────────────────────────────────────────────────────────
COLORS = {
    "TCS":     "#00C6FF",   # Cyan
    "Infosys": "#F72585",   # Magenta
    "Wipro":   "#FFD166",   # Gold
}
BG      = "#0D1117"
CARD    = "#161B22"
BORDER  = "#30363D"
TEXT    = "#E6EDF3"
SUBTEXT = "#8B949E"
GREEN   = "#3FB950"
RED     = "#F85149"

plt.rcParams.update({
    "figure.facecolor":  BG,
    "axes.facecolor":    CARD,
    "axes.edgecolor":    BORDER,
    "axes.labelcolor":   TEXT,
    "axes.titlecolor":   TEXT,
    "axes.titlesize":    13,
    "axes.labelsize":    10,
    "axes.titlepad":     14,
    "xtick.color":       SUBTEXT,
    "ytick.color":       SUBTEXT,
    "text.color":        TEXT,
    "grid.color":        BORDER,
    "grid.linewidth":    0.6,
    "grid.alpha":        0.5,
    "legend.facecolor":  CARD,
    "legend.edgecolor":  BORDER,
    "legend.labelcolor": TEXT,
    "legend.fontsize":   9,
    "font.family":       "DejaVu Sans",
    "figure.dpi":        130,
    "lines.linewidth":   1.8,
})

OUT_DIR = "output/figures"
os.makedirs(OUT_DIR, exist_ok=True)

TICKERS = ["TCS", "Infosys", "Wipro"]

def save(name):
    path = os.path.join(OUT_DIR, name)
    plt.savefig(path, dpi=130, bbox_inches="tight", facecolor=BG)
    print(f"  ✓  {name}")
    plt.close()

def section(n, title):
    print(f"\n{'─'*65}")
    print(f"  [{n}]  {title}")
    print(f"{'─'*65}")


# ══════════════════════════════════════════════════════════════════════════════
# 2. LOAD & VALIDATE DATA
# ══════════════════════════════════════════════════════════════════════════════
section(2, "LOAD & VALIDATE DATA")

dfs = {}
for t in TICKERS:
    df = pd.read_csv(f"data/{t}_stock.csv")
    dfs[t] = df
    print(f"  {t:8s} → {df.shape[0]} rows × {df.shape[1]} cols  |  "
          f"Cols: {list(df.columns)}")

combined = pd.read_csv("data/all_stocks_combined.csv")
print(f"\n  Combined → {combined.shape}")
print(f"  Sample:\n{combined.head(3).to_string(index=False)}")


# ══════════════════════════════════════════════════════════════════════════════
# 3. DATA CLEANING & FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════════════════════
section(3, "DATA CLEANING & FEATURE ENGINEERING")

cleaned = {}
for t, df in dfs.items():
    d = df.copy()

    # ── Parse dates ──────────────────────────────────────────────────────────
    d["Date"] = pd.to_datetime(d["Date"])
    d.sort_values("Date", inplace=True)
    d.reset_index(drop=True, inplace=True)

    # ── Duplicates ───────────────────────────────────────────────────────────
    n_dup = d.duplicated(subset="Date").sum()
    d.drop_duplicates(subset="Date", inplace=True)

    # ── Missing values ───────────────────────────────────────────────────────
    n_miss = d.isnull().sum().sum()
    d.ffill(inplace=True)   # forward-fill (industry standard for price data)

    # ── Validation ───────────────────────────────────────────────────────────
    assert (d["High"] >= d["Low"]).all(),   f"{t}: High < Low detected!"
    assert (d["Volume"] > 0).all(),         f"{t}: Non-positive volume!"
    assert (d["Close"] > 0).all(),          f"{t}: Non-positive close price!"

    # ── Derived features ─────────────────────────────────────────────────────
    d["Daily_Return"]  = d["Close"].pct_change() * 100          # %
    d["Log_Return"]    = np.log(d["Close"] / d["Close"].shift(1))
    d["MA_20"]         = d["Close"].rolling(20).mean()           # 20-day SMA
    d["MA_50"]         = d["Close"].rolling(50).mean()           # 50-day SMA
    d["MA_200"]        = d["Close"].rolling(200).mean()          # 200-day SMA
    d["EMA_20"]        = d["Close"].ewm(span=20).mean()          # 20-day EMA
    d["Volatility_20"] = d["Daily_Return"].rolling(20).std()     # rolling vol
    d["Vol_MA_20"]     = d["Volume"].rolling(20).mean()          # avg volume
    d["Gain_Loss"]     = np.where(d["Daily_Return"] >= 0, "Gain", "Loss")
    d["Month"]         = d["Date"].dt.to_period("M").astype(str)
    d["Month_Name"]    = d["Date"].dt.strftime("%b")
    d["Year"]          = d["Date"].dt.year
    d["Week_Day"]      = d["Date"].dt.day_name()

    # ── Bollinger Bands ───────────────────────────────────────────────────────
    d["BB_Mid"]  = d["Close"].rolling(20).mean()
    d["BB_Std"]  = d["Close"].rolling(20).std()
    d["BB_Upper"]= d["BB_Mid"] + 2 * d["BB_Std"]
    d["BB_Lower"]= d["BB_Mid"] - 2 * d["BB_Std"]

    # ── RSI ───────────────────────────────────────────────────────────────────
    delta = d["Close"].diff()
    gain  = delta.clip(lower=0).rolling(14).mean()
    loss  = (-delta.clip(upper=0)).rolling(14).mean()
    rs    = gain / loss
    d["RSI"] = 100 - (100 / (1 + rs))

    cleaned[t] = d
    print(f"  {t:8s} → Dups: {n_dup} | Missing: {n_miss} | "
          f"Features: {d.shape[1]} | Validation: ✓")

# Merge for cross-company analysis
close_df = pd.DataFrame({t: cleaned[t].set_index("Date")["Close"] for t in TICKERS})
ret_df   = close_df.pct_change() * 100


# ══════════════════════════════════════════════════════════════════════════════
# 4. EDA — SUMMARY STATISTICS
# ══════════════════════════════════════════════════════════════════════════════
section(4, "EXPLORATORY DATA ANALYSIS")

print(f"\n  {'Metric':<22}", end="")
for t in TICKERS: print(f"{t:>14}", end="")
print()
print("  " + "─" * 64)

metrics = {
    "Start Price (₹)":   lambda d: d["Close"].iloc[0],
    "End Price (₹)":     lambda d: d["Close"].iloc[-1],
    "Total Return (%)":  lambda d: (d["Close"].iloc[-1]/d["Close"].iloc[0]-1)*100,
    "Avg Daily Ret (%)": lambda d: d["Daily_Return"].mean(),
    "Volatility (%)":    lambda d: d["Daily_Return"].std(),
    "Max Price (₹)":     lambda d: d["High"].max(),
    "Min Price (₹)":     lambda d: d["Low"].min(),
    "Best Day (%)":      lambda d: d["Daily_Return"].max(),
    "Worst Day (%)":     lambda d: d["Daily_Return"].min(),
    "Avg Volume":        lambda d: d["Volume"].mean(),
}
for label, fn in metrics.items():
    print(f"  {label:<22}", end="")
    for t in TICKERS:
        val = fn(cleaned[t])
        print(f"{val:>14.2f}", end="")
    print()

print(f"\n  Correlation Matrix (Daily Returns):\n{ret_df.corr().round(3).to_string()}")


# ══════════════════════════════════════════════════════════════════════════════
# 5. VISUALIZATIONS
# ══════════════════════════════════════════════════════════════════════════════
section(5, "GENERATING PLOTS")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 1 — Closing Price Trend (all 3 companies, dual y-axis for TCS)
# ─────────────────────────────────────────────────────────────────────────────
fig, ax1 = plt.subplots(figsize=(16, 6), facecolor=BG)
ax2 = ax1.twinx()

ax1.set_facecolor(CARD)
ax2.set_facecolor(CARD)

d_tcs  = cleaned["TCS"]
d_info = cleaned["Infosys"]
d_wip  = cleaned["Wipro"]

ax1.plot(d_tcs["Date"],  d_tcs["Close"],  color=COLORS["TCS"],
         label="TCS", linewidth=2, alpha=0.9)
ax2.plot(d_info["Date"], d_info["Close"], color=COLORS["Infosys"],
         label="Infosys", linewidth=2, alpha=0.9)
ax2.plot(d_wip["Date"],  d_wip["Close"],  color=COLORS["Wipro"],
         label="Wipro", linewidth=2, alpha=0.9)

ax1.set_ylabel("TCS Price (₹)", color=COLORS["TCS"])
ax2.set_ylabel("Infosys / Wipro Price (₹)", color=TEXT)
ax1.tick_params(axis="y", colors=COLORS["TCS"])

ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=30, ha="right")

lines1, labs1 = ax1.get_legend_handles_labels()
lines2, labs2 = ax2.get_legend_handles_labels()
ax1.legend(lines1+lines2, labs1+labs2, loc="upper left", framealpha=0.8)
ax1.grid(True, axis="both", alpha=0.4)
ax1.set_title("Daily Closing Price — TCS | Infosys | Wipro  (2022–2024)",
              fontweight="bold", fontsize=14)
ax1.set_xlabel("Date")

plt.tight_layout()
save("plot_1_closing_price_trend.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 2 — Normalised Price (base=100 for fair comparison)
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(16, 6), facecolor=BG)
ax.set_facecolor(CARD)

for t in TICKERS:
    d  = cleaned[t]
    norm = d["Close"] / d["Close"].iloc[0] * 100
    ax.plot(d["Date"], norm, color=COLORS[t], label=t, linewidth=2)

ax.axhline(100, color=SUBTEXT, linewidth=1, linestyle="--", alpha=0.6,
           label="Base (Start = 100)")
ax.fill_between(cleaned["TCS"]["Date"],
                cleaned["TCS"]["Close"]/cleaned["TCS"]["Close"].iloc[0]*100,
                100, alpha=0.06, color=COLORS["TCS"])

ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f"))
ax.set_ylabel("Normalised Price (Start = 100)")
ax.set_xlabel("Date")
ax.set_title("Normalised Price Performance Comparison  (Jan 2022 = 100)",
             fontweight="bold", fontsize=14)
ax.legend(); ax.grid(True, alpha=0.4)
plt.tight_layout()
save("plot_2_normalised_performance.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 3 — Moving Averages (each company, 3 subplots)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(16, 14), facecolor=BG, sharex=True)
fig.suptitle("Moving Averages: MA-20 | MA-50 | MA-200",
             fontweight="bold", fontsize=15, y=1.01)

for ax, t in zip(axes, TICKERS):
    d = cleaned[t]
    ax.set_facecolor(CARD)
    ax.plot(d["Date"], d["Close"], color=COLORS[t],  linewidth=1.5,
            alpha=0.9, label="Close")
    ax.plot(d["Date"], d["MA_20"],  color="#FFD700", linewidth=1.3,
            linestyle="--", alpha=0.85, label="MA-20")
    ax.plot(d["Date"], d["MA_50"],  color="#FF8C00", linewidth=1.3,
            linestyle="-.", alpha=0.85, label="MA-50")
    ax.plot(d["Date"], d["MA_200"], color="#FF4500", linewidth=1.5,
            linestyle=":",  alpha=0.85, label="MA-200")
    ax.set_ylabel(f"{t} Price (₹)")
    ax.legend(loc="upper left", ncol=4, fontsize=8)
    ax.grid(True, alpha=0.35)
    ax.set_title(f"{t} — Moving Averages", fontsize=12)

axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout()
save("plot_3_moving_averages.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 4 — Daily Returns Distribution (histogram + KDE)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5), facecolor=BG)
fig.suptitle("Daily Returns Distribution", fontweight="bold", fontsize=14)

for ax, t in zip(axes, TICKERS):
    d    = cleaned[t].dropna(subset=["Daily_Return"])
    col  = COLORS[t]
    ax.set_facecolor(CARD)
    ax.hist(d["Daily_Return"], bins=60, color=col, alpha=0.45,
            edgecolor="none", density=True)
    # KDE line
    from scipy.stats import gaussian_kde
    kde = gaussian_kde(d["Daily_Return"].dropna())
    xs  = np.linspace(d["Daily_Return"].min(), d["Daily_Return"].max(), 300)
    ax.plot(xs, kde(xs), color=col, linewidth=2.5)

    mu  = d["Daily_Return"].mean()
    std = d["Daily_Return"].std()
    ax.axvline(0,  color=SUBTEXT, linewidth=1,   linestyle="--", alpha=0.7)
    ax.axvline(mu, color=GREEN,   linewidth=1.5, linestyle="--",
               label=f"Mean: {mu:.3f}%")

    ax.set_title(f"{t}\nσ = {std:.2f}%")
    ax.set_xlabel("Daily Return (%)")
    ax.set_ylabel("Density" if t == "TCS" else "")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)

plt.tight_layout()
save("plot_4_returns_distribution.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 5 — Rolling Volatility (20-day)
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(16, 5), facecolor=BG)
ax.set_facecolor(CARD)

for t in TICKERS:
    d = cleaned[t].dropna(subset=["Volatility_20"])
    ax.plot(d["Date"], d["Volatility_20"], color=COLORS[t],
            label=t, linewidth=1.6, alpha=0.9)

ax.fill_between(cleaned["TCS"]["Date"].iloc[20:],
                cleaned["TCS"]["Volatility_20"].iloc[20:],
                alpha=0.08, color=COLORS["TCS"])

ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")
ax.set_ylabel("Rolling 20-Day Volatility (%)")
ax.set_xlabel("Date")
ax.set_title("20-Day Rolling Volatility  —  Higher = More Risky",
             fontweight="bold", fontsize=13)
ax.legend(); ax.grid(True, alpha=0.4)
plt.tight_layout()
save("plot_5_rolling_volatility.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 6 — Bollinger Bands (TCS, most price action)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(16, 13), facecolor=BG, sharex=True)
fig.suptitle("Bollinger Bands (20-day SMA ± 2σ)",
             fontweight="bold", fontsize=14, y=1.01)

for ax, t in zip(axes, TICKERS):
    d   = cleaned[t].dropna(subset=["BB_Upper"])
    col = COLORS[t]
    ax.set_facecolor(CARD)
    ax.plot(d["Date"], d["Close"],    color=col,    linewidth=1.6, label="Close")
    ax.plot(d["Date"], d["BB_Mid"],   color="white",linewidth=1.0,
            linestyle="--", alpha=0.6, label="SMA-20")
    ax.plot(d["Date"], d["BB_Upper"], color=GREEN,  linewidth=1.0,
            linestyle=":",  alpha=0.8, label="Upper Band")
    ax.plot(d["Date"], d["BB_Lower"], color=RED,    linewidth=1.0,
            linestyle=":",  alpha=0.8, label="Lower Band")
    ax.fill_between(d["Date"], d["BB_Upper"], d["BB_Lower"],
                    alpha=0.08, color=col)
    ax.set_ylabel(f"{t} (₹)")
    ax.legend(loc="upper left", ncol=4, fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_title(f"{t} — Bollinger Bands", fontsize=11)

axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout()
save("plot_6_bollinger_bands.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 7 — Volume Analysis (bar chart + MA overlay)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(16, 11), facecolor=BG, sharex=True)
fig.suptitle("Daily Trading Volume with 20-Day Moving Average",
             fontweight="bold", fontsize=14, y=1.01)

for ax, t in zip(axes, TICKERS):
    d   = cleaned[t]
    col = COLORS[t]
    ax.set_facecolor(CARD)
    bar_colors = [GREEN if r >= 0 else RED
                  for r in d["Daily_Return"].fillna(0)]
    ax.bar(d["Date"], d["Volume"]/1e6, color=bar_colors,
           alpha=0.6, width=1, label="Volume (M)")
    ax.plot(d["Date"], d["Vol_MA_20"]/1e6, color="white",
            linewidth=1.5, label="20-day Avg")
    ax.set_ylabel("Volume (Millions)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(True, axis="y", alpha=0.3)
    ax.set_title(f"{t} — Volume  (Green=Up Day, Red=Down Day)", fontsize=11)

axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout()
save("plot_7_volume_analysis.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 8 — Correlation Heatmap + Scatter Matrix
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
fig.suptitle("Inter-Stock Correlation Analysis",
             fontweight="bold", fontsize=14)

# Heatmap
ax = axes[0]; ax.set_facecolor(CARD)
corr = ret_df.corr()
mask = np.zeros_like(corr, dtype=bool)
np.fill_diagonal(mask, True)
sns.heatmap(corr, ax=ax, annot=True, fmt=".3f", cmap="coolwarm",
            vmin=-1, vmax=1, square=True, linewidths=2,
            linecolor=BG,
            annot_kws={"size": 13, "weight": "bold", "color": "white"},
            cbar_kws={"shrink": 0.8})
ax.set_title("Return Correlation Matrix", fontsize=12)
ax.tick_params(colors=TEXT)

# Scatter: TCS vs Infosys returns
ax2 = axes[1]; ax2.set_facecolor(CARD)
merged = ret_df.dropna()
ax2.scatter(merged["TCS"], merged["Infosys"],
            alpha=0.35, s=18, color=COLORS["Infosys"], edgecolors="none")
# Regression line
m, b = np.polyfit(merged["TCS"], merged["Infosys"], 1)
xs   = np.linspace(merged["TCS"].min(), merged["TCS"].max(), 200)
ax2.plot(xs, m*xs+b, color=COLORS["TCS"], linewidth=2,
         label=f"y={m:.2f}x+{b:.3f}")
ax2.axhline(0, color=SUBTEXT, linewidth=0.8, linestyle="--")
ax2.axvline(0, color=SUBTEXT, linewidth=0.8, linestyle="--")
ax2.set_xlabel("TCS Daily Return (%)")
ax2.set_ylabel("Infosys Daily Return (%)")
ax2.set_title("TCS vs Infosys — Return Scatter", fontsize=12)
ax2.legend(); ax2.grid(True, alpha=0.3)

plt.tight_layout()
save("plot_8_correlation.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 9 — Monthly Average Returns Heatmap
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 5), facecolor=BG)
ax.set_facecolor(CARD)

MONTH_ORDER = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]

heat_data = {}
for t in TICKERS:
    d = cleaned[t].dropna(subset=["Daily_Return"])
    d["Mon"] = d["Date"].dt.strftime("%b")
    monthly  = d.groupby("Mon")["Daily_Return"].mean()
    heat_data[t] = [monthly.get(m, 0) for m in MONTH_ORDER]

heat_df = pd.DataFrame(heat_data, index=MONTH_ORDER).T

sns.heatmap(heat_df, ax=ax, annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, linewidths=1.5, linecolor=BG,
            annot_kws={"size": 10},
            cbar_kws={"label": "Avg Daily Return (%)", "shrink": 0.7})
ax.set_title("Monthly Average Daily Returns Heatmap  (%)  — Green=Positive",
             fontweight="bold", fontsize=13)
ax.set_xlabel("Month"); ax.set_ylabel("")
plt.tight_layout()
save("plot_9_monthly_returns_heatmap.png")

# ─────────────────────────────────────────────────────────────────────────────
# PLOT 10 — RSI (Relative Strength Index)
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(16, 11), facecolor=BG, sharex=True)
fig.suptitle("RSI — Relative Strength Index (14-day)",
             fontweight="bold", fontsize=14, y=1.01)

for ax, t in zip(axes, TICKERS):
    d   = cleaned[t].dropna(subset=["RSI"])
    col = COLORS[t]
    ax.set_facecolor(CARD)
    ax.plot(d["Date"], d["RSI"], color=col, linewidth=1.5, label="RSI-14")
    ax.axhline(70, color=RED,    linewidth=1.2, linestyle="--",
               alpha=0.8, label="Overbought (70)")
    ax.axhline(30, color=GREEN,  linewidth=1.2, linestyle="--",
               alpha=0.8, label="Oversold (30)")
    ax.fill_between(d["Date"], d["RSI"], 70,
                    where=(d["RSI"] > 70), alpha=0.15, color=RED)
    ax.fill_between(d["Date"], d["RSI"], 30,
                    where=(d["RSI"] < 30), alpha=0.15, color=GREEN)
    ax.set_ylim(0, 100)
    ax.set_ylabel("RSI")
    ax.legend(loc="upper right", fontsize=8, ncol=3)
    ax.grid(True, alpha=0.3)
    ax.set_title(f"{t} — RSI (>70 Overbought | <30 Oversold)", fontsize=11)

axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha="right")
plt.tight_layout()
save("plot_10_rsi.png")


# ══════════════════════════════════════════════════════════════════════════════
# 6. KEY INSIGHTS & FINDINGS
# ══════════════════════════════════════════════════════════════════════════════
section(6, "KEY INSIGHTS & FINDINGS")

for t in TICKERS:
    d  = cleaned[t]
    ret_total = (d["Close"].iloc[-1] / d["Close"].iloc[0] - 1) * 100
    vol       = d["Daily_Return"].std()
    best_day  = d.loc[d["Daily_Return"].idxmax(), ["Date","Daily_Return"]]
    worst_day = d.loc[d["Daily_Return"].idxmin(), ["Date","Daily_Return"]]
    max_price = d.loc[d["High"].idxmax(),  ["Date","High"]]
    min_price = d.loc[d["Low"].idxmin(),   ["Date","Low"]]
    print(f"\n  ── {t} ────────────────────────────────────────────")
    print(f"     Total Return     : {ret_total:+.2f}%")
    print(f"     Daily Volatility : {vol:.3f}%  (annualised ~{vol*np.sqrt(252):.1f}%)")
    print(f"     Best Day         : {best_day['Date'].date()}  +{best_day['Daily_Return']:.2f}%")
    print(f"     Worst Day        : {worst_day['Date'].date()}  {worst_day['Daily_Return']:.2f}%")
    print(f"     All-Time High    : ₹{max_price['High']:.2f}  ({max_price['Date'].date()})")
    print(f"     All-Time Low     : ₹{min_price['Low']:.2f}  ({min_price['Date'].date()})")

corr_tcs_info = ret_df["TCS"].corr(ret_df["Infosys"])
corr_tcs_wip  = ret_df["TCS"].corr(ret_df["Wipro"])
corr_info_wip = ret_df["Infosys"].corr(ret_df["Wipro"])
print(f"\n  ── Correlation (Daily Returns) ─────────────────────")
print(f"     TCS ↔ Infosys : {corr_tcs_info:.3f}")
print(f"     TCS ↔ Wipro   : {corr_tcs_wip:.3f}")
print(f"     Infosys ↔ Wipro:{corr_info_wip:.3f}")
print(f"\n  ✓ All 10 plots saved to: {OUT_DIR}/")
print(f"\n{'═'*65}")
print(f"  ANALYSIS COMPLETE")
print(f"{'═'*65}")