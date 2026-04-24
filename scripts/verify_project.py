#!/usr/bin/env python3
"""
VERIFICATION CHECKLIST — Run this to verify everything works!
═══════════════════════════════════════════════════════════════════════════
"""

import os
import sys

print("╔" + "═"*75 + "╗")
print("║" + " "*20 + "STOCK PROJECT VERIFICATION" + " "*29 + "║")
print("╚" + "═"*75 + "╝\n")

errors = []
warnings = []

# ── Test 1: Check folder structure ────────────────────────────────────────
print("📁 [1/6] Checking folder structure...")
required_folders = [
    "data",
    "scripts", 
    "notebooks",
    "output/figures"
]

for folder in required_folders:
    if os.path.exists(folder):
        print(f"  ✓ {folder}/")
    else:
        errors.append(f"Missing folder: {folder}/")
        print(f"  ❌ {folder}/ — MISSING!")

# ── Test 2: Check data files ──────────────────────────────────────────────
print("\n📊 [2/6] Checking data files...")
data_files = {
    "data/TCS_stock.csv": "TCS stock data",
    "data/Infosys_stock.csv": "Infosys stock data",
    "data/Wipro_stock.csv": "Wipro stock data",
    "data/all_stocks_combined.csv": "Combined dataset",
}

for filepath, desc in data_files.items():
    if os.path.exists(filepath):
        size_kb = os.path.getsize(filepath) // 1024
        print(f"  ✓ {filepath} ({size_kb} KB)")
    else:
        errors.append(f"Missing: {filepath}")
        print(f"  ❌ {filepath} — MISSING!")

# ── Test 3: Check scripts ─────────────────────────────────────────────────
print("\n🐍 [3/6] Checking scripts...")
scripts = {
    "scripts/generate_data.py": "Data generator (synthetic)",
    "scripts/analysis.py": "Main analysis script",
    "scripts/build_notebook.py": "Notebook builder",
}

for filepath, desc in scripts.items():
    if os.path.exists(filepath):
        print(f"  ✓ {filepath}")
    else:
        errors.append(f"Missing script: {filepath}")
        print(f"  ❌ {filepath} — MISSING!")

# ── Test 4: Check notebook ────────────────────────────────────────────────
print("\n📓 [4/6] Checking notebook...")
if os.path.exists("notebooks/Stock_Price_Analysis.ipynb"):
    print(f"  ✓ notebooks/Stock_Price_Analysis.ipynb")
else:
    errors.append("Missing: notebooks/Stock_Price_Analysis.ipynb")
    print(f"  ❌ Notebook missing!")

# ── Test 5: Check dashboard ───────────────────────────────────────────────
print("\n🌐 [5/6] Checking dashboard...")
if os.path.exists("dashboard.html"):
    size_kb = os.path.getsize("dashboard.html") // 1024
    print(f"  ✓ dashboard.html ({size_kb} KB)")
    if size_kb < 100:
        warnings.append("Dashboard seems small — may be missing embedded data")
else:
    errors.append("Missing: dashboard.html")
    print(f"  ❌ dashboard.html — MISSING!")

# ── Test 6: Validate CSV data ─────────────────────────────────────────────
print("\n🔍 [6/6] Validating CSV data integrity...")
try:
    import pandas as pd
    
    for ticker in ["TCS", "Infosys", "Wipro"]:
        df = pd.read_csv(f"data/{ticker}_stock.csv")
        
        # Check columns
        required_cols = ["Date", "Open", "High", "Low", "Close", "Volume"]
        missing_cols = [c for c in required_cols if c not in df.columns]
        
        if missing_cols:
            errors.append(f"{ticker}_stock.csv missing columns: {missing_cols}")
            print(f"  ❌ {ticker}: Missing columns {missing_cols}")
        elif len(df) < 100:
            warnings.append(f"{ticker}_stock.csv has only {len(df)} rows (expected 700+)")
            print(f"  ⚠️  {ticker}: Only {len(df)} rows (expected 700+)")
        else:
            print(f"  ✓ {ticker}_stock.csv: {len(df)} rows, all columns present")
            
except ImportError:
    warnings.append("pandas not installed — skipping data validation")
    print("  ⚠️  pandas not found, skipping validation")
except Exception as e:
    errors.append(f"Data validation error: {str(e)}")
    print(f"  ❌ Validation failed: {e}")

# ── Final Report ──────────────────────────────────────────────────────────
print("\n" + "─"*77)
print("FINAL REPORT".center(77))
print("─"*77)

if not errors and not warnings:
    print("\n🎉 ✅ ALL CHECKS PASSED! Your project is ready to use.\n")
    print("Next steps:")
    print("  1. Run: cd scripts && python3 analysis.py")
    print("  2. Open: dashboard.html in your browser")
    print("  3. View: notebooks/Stock_Price_Analysis.ipynb in Jupyter\n")
    exit(0)
    
if warnings:
    print(f"\n⚠️  WARNINGS ({len(warnings)}):")
    for w in warnings:
        print(f"  • {w}")
        
if errors:
    print(f"\n❌ ERRORS ({len(errors)}):")
    for e in errors:
        print(f"  • {e}")
    print("\n⚠️  Fix these errors before running the project!")
    exit(1)
else:
    print("\n✅ No critical errors, but check the warnings above.\n")
    exit(0)
