"""
generate_data.py
-----------------
Creates a synthetic e-commerce transaction dataset with intentionally
embedded data-quality issues and anomalies, so downstream validation
and anomaly-detection scripts have real problems to find.

This mimics the kind of transactional export you'd audit for
completeness, validity, and unusual patterns (duplicate transactions,
negative quantities, price outliers, backdated entries, orphaned
customer IDs).
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

N_ROWS = 20000
N_CUSTOMERS = 1500
N_PRODUCTS = 120

categories = ["Apparel", "Electronics", "Home Decor", "Grocery", "Accessories"]
regions = ["North", "South", "East", "West", "Central"]

start_date = datetime(2025, 1, 1)
end_date = datetime(2025, 12, 31)
date_range_days = (end_date - start_date).days

customer_ids = [f"CUST{str(i).zfill(5)}" for i in range(1, N_CUSTOMERS + 1)]
product_ids = [f"PROD{str(i).zfill(4)}" for i in range(1, N_PRODUCTS + 1)]
product_price = {p: round(np.random.uniform(150, 8000), 2) for p in product_ids}
product_category = {p: random.choice(categories) for p in product_ids}

rows = []
for i in range(1, N_ROWS + 1):
    txn_id = f"TXN{str(i).zfill(6)}"
    cust = random.choice(customer_ids)
    prod = random.choice(product_ids)
    qty = random.randint(1, 5)
    unit_price = product_price[prod]
    txn_date = start_date + timedelta(days=random.randint(0, date_range_days))
    region = random.choice(regions)
    amount = round(qty * unit_price, 2)

    rows.append({
        "transaction_id": txn_id,
        "customer_id": cust,
        "product_id": prod,
        "category": product_category[prod],
        "quantity": qty,
        "unit_price": unit_price,
        "transaction_amount": amount,
        "transaction_date": txn_date.strftime("%Y-%m-%d"),
        "region": region,
    })

df = pd.DataFrame(rows)

# ---- Inject deliberate anomalies / data-quality issues ----

# 1. Duplicate transactions (same txn_id repeated) — ~0.5%
dupe_idx = df.sample(n=100, random_state=1).index
dupes = df.loc[dupe_idx].copy()
df = pd.concat([df, dupes], ignore_index=True)

# 2. Negative quantities (data entry errors) — 40 rows
neg_idx = df.sample(n=40, random_state=2).index
df.loc[neg_idx, "quantity"] = -df.loc[neg_idx, "quantity"]
df.loc[neg_idx, "transaction_amount"] = df.loc[neg_idx, "quantity"] * df.loc[neg_idx, "unit_price"]

# 3. Extreme price outliers (possible fraud / fat-finger errors) — 25 rows
outlier_idx = df.sample(n=25, random_state=3).index
df.loc[outlier_idx, "unit_price"] = df.loc[outlier_idx, "unit_price"] * np.random.uniform(15, 40, size=len(outlier_idx))
df.loc[outlier_idx, "transaction_amount"] = df.loc[outlier_idx, "quantity"] * df.loc[outlier_idx, "unit_price"]

# 4. Zero-amount transactions (broken records) — 30 rows
zero_idx = df.sample(n=30, random_state=4).index
df.loc[zero_idx, "transaction_amount"] = 0
df.loc[zero_idx, "unit_price"] = 0

# 5. Missing customer_id (orphaned records) — 50 rows
missing_cust_idx = df.sample(n=50, random_state=5).index
df.loc[missing_cust_idx, "customer_id"] = None

# 6. Backdated / future-dated transactions (outside valid business window) — 20 rows
future_idx = df.sample(n=20, random_state=6).index
df.loc[future_idx, "transaction_date"] = "2026-06-15"  # future date
backdate_idx = df.sample(n=20, random_state=7).index
df.loc[backdate_idx, "transaction_date"] = "2019-01-01"  # implausibly old

# 7. Invalid region codes (free-text entry errors) — 15 rows
bad_region_idx = df.sample(n=15, random_state=8).index
df.loc[bad_region_idx, "region"] = "unknown"

# Shuffle so anomalies aren't clustered at the end
df = df.sample(frac=1, random_state=9).reset_index(drop=True)

df.to_csv("/home/claude/audit_project/data/transactions.csv", index=False)
print(f"Generated {len(df)} rows -> data/transactions.csv")
