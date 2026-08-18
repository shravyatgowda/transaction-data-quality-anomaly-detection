"""
anomaly_detection.py
---------------------
Runs the same exception-based control tests described in
sql/validation_checks.sql directly against the CSV (so this project
is runnable end-to-end without a database), then produces:

  1. outputs/exception_summary.csv   -> counts per check (dashboard feed)
  2. outputs/flagged_transactions.csv -> every flagged row + reason(s)
  3. outputs/data_quality_report.md   -> human-readable summary report

This mirrors a real data-quality / control-testing workflow: define
business rules, run exception tests, quantify the impact, and report
findings in a way stakeholders can act on.
"""

import pandas as pd
import numpy as np

INPUT_PATH = "/home/claude/audit_project/data/transactions.csv"
OUT_DIR = "/home/claude/audit_project/outputs"

df = pd.read_csv(INPUT_PATH, dtype={"customer_id": "string"})
total_rows = len(df)

flags = []  # list of (transaction_id, check_name) tuples

def flag(mask, check_name):
    ids = df.loc[mask, "transaction_id"].tolist()
    for tid in ids:
        flags.append((tid, check_name))
    return len(ids)

results = {}

# CHECK 1: Duplicate transaction IDs
dup_mask = df["transaction_id"].duplicated(keep=False)
results["Duplicate transaction_id"] = flag(dup_mask, "Duplicate transaction_id")

# CHECK 2: Negative quantities
neg_qty_mask = df["quantity"] <= 0
results["Negative quantity"] = flag(neg_qty_mask, "Negative quantity")

# CHECK 3: Price outliers via z-score per category
df["category_mean"] = df.groupby("category")["unit_price"].transform("mean")
df["category_std"] = df.groupby("category")["unit_price"].transform("std")
df["price_zscore"] = (df["unit_price"] - df["category_mean"]) / df["category_std"]
outlier_mask = df["price_zscore"].abs() > 3
results["Price outlier (>3 std dev from category mean)"] = flag(outlier_mask, "Price outlier")

# CHECK 4: Zero-amount transactions
zero_amt_mask = df["transaction_amount"] == 0
results["Zero transaction amount"] = flag(zero_amt_mask, "Zero transaction amount")

# CHECK 5: Missing customer_id
missing_cust_mask = df["customer_id"].isna() | (df["customer_id"].str.strip() == "")
results["Missing customer_id"] = flag(missing_cust_mask, "Missing customer_id")

# CHECK 6: Transactions outside valid fiscal window
df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
date_mask = (df["transaction_date"] < "2025-01-01") | (df["transaction_date"] > "2025-12-31")
results["Date outside fiscal window (2025)"] = flag(date_mask, "Date outside fiscal window")

# CHECK 7: Invalid region codes
valid_regions = {"North", "South", "East", "West", "Central"}
region_mask = ~df["region"].isin(valid_regions)
results["Invalid region code"] = flag(region_mask, "Invalid region code")

# ---- Build outputs ----

# 1. Exception summary (dashboard feed)
summary_df = pd.DataFrame(
    [{"check_name": k, "exception_count": v, "pct_of_total": round(v / total_rows * 100, 3)}
     for k, v in results.items()]
)
summary_df.to_csv(f"{OUT_DIR}/exception_summary.csv", index=False)

# 2. Flagged transactions detail (with reasons combined per transaction)
flags_df = pd.DataFrame(flags, columns=["transaction_id", "reason"])
flags_grouped = flags_df.groupby("transaction_id")["reason"].apply(lambda x: "; ".join(sorted(set(x)))).reset_index()
flagged_detail = df.merge(flags_grouped, on="transaction_id", how="inner")
flagged_detail = flagged_detail.drop(columns=["category_mean", "category_std", "price_zscore"], errors="ignore")
flagged_detail.to_csv(f"{OUT_DIR}/flagged_transactions.csv", index=False)

# 3. Human-readable markdown report
total_flagged = flags_df["transaction_id"].nunique()
error_rate_before = round(total_flagged / total_rows * 100, 2)

report_lines = []
report_lines.append("# Data Quality & Anomaly Detection Report\n")
report_lines.append(f"**Dataset:** transactions.csv  \n**Total records:** {total_rows:,}  \n")
report_lines.append(f"**Total flagged (unique transactions):** {total_flagged:,} ({error_rate_before}% of dataset)\n")
report_lines.append("## Exception Summary by Control Test\n")
report_lines.append("| Check | Exceptions Found | % of Total Records |")
report_lines.append("|---|---|---|")
for _, row in summary_df.iterrows():
    report_lines.append(f"| {row['check_name']} | {row['exception_count']} | {row['pct_of_total']}% |")

report_lines.append("\n## Methodology\n")
report_lines.append(
    "Each check represents an independent business-rule / control test, run "
    "as an exception-based sweep across the full dataset rather than a manual "
    "sample. Transactions can be flagged by more than one check; "
    "`flagged_transactions.csv` lists every flagged record with all applicable "
    "reasons combined.\n"
)
report_lines.append(
    "The price-outlier check uses a per-category z-score "
    "(> 3 standard deviations from the category mean), a standard statistical "
    "approach for surfacing pricing anomalies that simple min/max thresholds "
    "would miss.\n"
)

with open(f"{OUT_DIR}/data_quality_report.md", "w") as f:
    f.write("\n".join(report_lines))

print("Done. Outputs written to:", OUT_DIR)
print(summary_df.to_string(index=False))
print(f"\nTotal unique flagged transactions: {total_flagged} ({error_rate_before}% of {total_rows})")
