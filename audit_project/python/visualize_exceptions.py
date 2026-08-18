"""
visualize_exceptions.py
------------------------
Builds a simple bar chart of exception counts by check, the kind of
visual you'd drop into a Power BI/Tableau data-quality dashboard.
Reads outputs/exception_summary.csv produced by anomaly_detection.py.
"""

import pandas as pd
import matplotlib.pyplot as plt

OUT_DIR = "/home/claude/audit_project/outputs"

df = pd.read_csv(f"{OUT_DIR}/exception_summary.csv").sort_values("exception_count", ascending=True)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(df["check_name"], df["exception_count"], color="#1F3864")
ax.set_xlabel("Number of Flagged Transactions")
ax.set_title("Data Quality Exceptions by Control Test")
ax.bar_label(bars, padding=3)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/exception_summary_chart.png", dpi=150)
print("Saved chart -> outputs/exception_summary_chart.png")
