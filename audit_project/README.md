# Transaction Data Quality & Anomaly Detection

A personal practice project simulating an audit-style data validation
and exception-testing workflow on transactional data — built to
develop hands-on skill with the kind of control-testing, anomaly
detection, and data quality assurance work relevant to audit
technology and data analyst roles.

> **Note on scope:** This is a self-directed learning project using a
> synthetic dataset, not client or employer work. It's meant to
> demonstrate a real, working approach to exception-based data
> validation — the same technique referenced in my resume as an
> "exception-based control-testing" workflow.

## What this project does

1. **Generates a synthetic transaction dataset** (`python/generate_data.py`)
   — 20,000+ e-commerce-style transactions with deliberately embedded
   data-quality issues: duplicates, negative quantities, price
   outliers, zero-amount records, missing customer IDs, out-of-window
   dates, and invalid region codes.

2. **Runs exception-based control tests** against that data, in two
   equivalent forms:
   - `sql/validation_checks.sql` — SQL queries you'd run against a
     database table, including a per-category statistical outlier
     test (z-score > 3 standard deviations).
   - `python/anomaly_detection.py` — the same checks implemented in
     pandas, runnable directly on the CSV without a database.

3. **Produces audit-style outputs** in `outputs/`:
   - `exception_summary.csv` — exception counts per check (the kind
     of feed you'd point a Power BI/Tableau dashboard at)
   - `flagged_transactions.csv` — every flagged transaction with the
     specific rule(s) it violated
   - `data_quality_report.md` — a human-readable summary report
   - `exception_summary_chart.png` — a bar chart visualizing
     exceptions by check

## How to run it

```bash
pip install pandas numpy matplotlib

python python/generate_data.py          # creates data/transactions.csv
python python/anomaly_detection.py       # runs checks, writes outputs/
python python/visualize_exceptions.py    # creates the summary chart
```

To run the SQL version instead, load `data/transactions.csv` into any
SQL database (Postgres, MySQL, SQLite) as a table named
`transactions`, then run `sql/validation_checks.sql`.

## Methodology notes

- Each check is an independent business-rule test (uniqueness,
  referential integrity, valid ranges, valid categorical values,
  statistical outliers) — the same logic underlying exception-based
  audit sampling, just applied to 100% of records instead of a
  sample.
- The price-outlier check uses a per-category z-score rather than a
  fixed threshold, since a flat cutoff would flag legitimate premium
  Electronics items as outliers relative to cheaper Grocery items.
- A transaction can fail more than one check; `flagged_transactions.csv`
  combines all applicable reasons per transaction rather than
  double-counting.

## Tech stack

Python (pandas, numpy, matplotlib), SQL (ANSI-standard, portable
across Postgres/MySQL/SQLite with minor syntax adjustments noted in
comments).

## Possible extensions

- Load outputs into an actual Power BI/Tableau dashboard for
  interactive filtering by check type, region, or category
- Add a rules-config file (YAML/JSON) so business rules can be edited
  without touching code
- Add time-series anomaly detection (e.g., sudden spikes in daily
  transaction volume) alongside the current row-level checks
