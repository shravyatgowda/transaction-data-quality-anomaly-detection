# Data Quality & Anomaly Detection Report

**Dataset:** transactions.csv  
**Total records:** 20,100  

**Total flagged (unique transactions):** 294 (1.46% of dataset)

## Exception Summary by Control Test

| Check | Exceptions Found | % of Total Records |
|---|---|---|
| Duplicate transaction_id | 200 | 0.995% |
| Negative quantity | 40 | 0.199% |
| Price outlier (>3 std dev from category mean) | 22 | 0.109% |
| Zero transaction amount | 30 | 0.149% |
| Missing customer_id | 50 | 0.249% |
| Date outside fiscal window (2025) | 40 | 0.199% |
| Invalid region code | 15 | 0.075% |

## Methodology

Each check represents an independent business-rule / control test, run as an exception-based sweep across the full dataset rather than a manual sample. Transactions can be flagged by more than one check; `flagged_transactions.csv` lists every flagged record with all applicable reasons combined.

The price-outlier check uses a per-category z-score (> 3 standard deviations from the category mean), a standard statistical approach for surfacing pricing anomalies that simple min/max thresholds would miss.
