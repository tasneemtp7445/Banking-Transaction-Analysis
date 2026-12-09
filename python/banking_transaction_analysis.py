"""
Project 2: Banking Transaction Analysis (BFSI Domain)
Step 4: Exploratory Data Analysis, Behavioral Segmentation & Anomaly Flagging

Note on Scope:
This script identifies statistical outliers (unusual transaction values) using IQR and Z-score
methods for operational review/escalation. It intentionally avoids claiming validated fraud
detection, as labeled fraud ground-truth data is not part of this dataset.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. Load Raw & Cleaned Datasets
RAW_TXN_PATH = "../data/raw/transactions_raw.csv"
CLEAN_TXN_PATH = "../data/cleaned/transactions_cleaned.csv"
CUSTOMERS_PATH = "../data/cleaned/customers_cleaned.csv"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

df_raw = pd.read_csv(RAW_TXN_PATH)
df_txns = pd.read_csv(CLEAN_TXN_PATH)
df_cust = pd.read_csv(CUSTOMERS_PATH)

print("=== 1. DATA QUALITY AUDIT SUMMARY ===")
print(f"Raw transaction rows:     {len(df_raw):,}")
print(f"Duplicate rows in raw:    {df_raw.duplicated(subset=['transaction_id']).sum()}")
print(f"Missing values in raw:\n{df_raw.isnull().sum()[df_raw.isnull().sum() > 0]}")
print(f"Cleaned transaction rows: {len(df_txns):,}\n")

# Parse dates and merge customer profile
df_txns["transaction_date"] = pd.to_datetime(df_txns["transaction_date"])
df_txns["abs_amount"] = df_txns["amount"].abs()
df_txns["flow_direction"] = np.where(df_txns["amount"] >= 0, "Inflow (+)", "Outflow (-)")
df_txns["year_month"] = df_txns["transaction_date"].dt.to_period("M").astype(str)

df_merged = df_txns.merge(
    df_cust[["customer_id", "city", "customer_segment", "age", "gender"]],
    on="customer_id",
    how="left"
)

# Filter to Completed transactions for financial metrics
df_comp = df_merged[df_merged["status"] == "Completed"].copy()

# 2. Transaction Distribution by Type & Channel
print("=== 2. TRANSACTION DISTRIBUTION BY TYPE ===")
type_summary = df_comp.groupby("transaction_type").agg(
    txn_count=("transaction_id", "count"),
    gross_volume_inr=("abs_amount", "sum"),
    net_flow_inr=("amount", "sum"),
    mean_amount_inr=("abs_amount", "mean"),
    median_amount_inr=("abs_amount", "median")
).round(2)
print(type_summary, "\n")
type_summary.to_csv(os.path.join(OUTPUT_DIR, "summary_by_transaction_type.csv"))

print("=== 3. TRANSACTION DISTRIBUTION BY CHANNEL ===")
channel_summary = df_comp.groupby("channel").agg(
    txn_count=("transaction_id", "count"),
    share_pct=("transaction_id", lambda x: round(len(x) / len(df_comp) * 100, 2)),
    gross_volume_inr=("abs_amount", "sum")
).round(2)
print(channel_summary, "\n")
channel_summary.to_csv(os.path.join(OUTPUT_DIR, "summary_by_channel.csv"))

# 3. Monthly Transaction Trends
print("=== 4. MONTHLY TRANSACTION TRENDS ===")
monthly_summary = df_comp.groupby("year_month").agg(
    txn_count=("transaction_id", "count"),
    active_customers=("customer_id", "nunique"),
    inflows_inr=("amount", lambda x: x[x > 0].sum()),
    outflows_inr=("amount", lambda x: x[x < 0].abs().sum()),
    net_flow_inr=("amount", "sum")
).round(2)
print(monthly_summary, "\n")
monthly_summary.to_csv(os.path.join(OUTPUT_DIR, "monthly_transaction_trends.csv"))

# 4. Customer Activity Summaries
print("=== 5. TOP 10 CUSTOMERS BY GROSS TRANSACTION VOLUME ===")
cust_activity = df_comp.groupby(["customer_id", "account_type", "customer_segment", "city"]).agg(
    txn_count=("transaction_id", "count"),
    gross_volume_inr=("abs_amount", "sum"),
    net_flow_inr=("amount", "sum"),
    avg_txn_inr=("abs_amount", "mean")
).round(2).sort_values("gross_volume_inr", ascending=False)
print(cust_activity.head(10), "\n")
cust_activity.to_csv(os.path.join(OUTPUT_DIR, "customer_activity_summary.csv"))

# 5. Identifying Unusual Values for Further Investigation (IQR & Z-Score Outlier Flagging)
Q1 = df_comp["abs_amount"].quantile(0.25)
Q3 = df_comp["abs_amount"].quantile(0.75)
IQR = Q3 - Q1
upper_iqr_threshold = Q3 + 3.0 * IQR  # Extreme outlier fence (3x IQR)

mean_val = df_comp["abs_amount"].mean()
std_val = df_comp["abs_amount"].std()
df_comp["z_score"] = (df_comp["abs_amount"] - mean_val) / std_val

unusual_txns = df_comp[
    (df_comp["abs_amount"] > upper_iqr_threshold) | (df_comp["z_score"].abs() > 3.5)
].sort_values("abs_amount", ascending=False)

print("=== 6. UNUSUAL TRANSACTION VALUES FLAGGED FOR INVESTIGATION ===")
print(f"Extreme IQR Threshold (Q3 + 3*IQR): INR {upper_iqr_threshold:,.2f}")
print(f"Total flagged unusual transactions: {len(unusual_txns)}")
print(unusual_txns[["transaction_id", "customer_id", "transaction_date", "transaction_type", "channel", "amount", "z_score"]].head(10).to_string(index=False))
unusual_txns.to_csv(os.path.join(OUTPUT_DIR, "flagged_unusual_transactions.csv"), index=False)

# 6. Generate Clean Visualizations for Documentation / GitHub README
plt.style.use("seaborn-v0_8-whitegrid")

# Chart 1: Monthly Inflows vs Outflows
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(monthly_summary))
width = 0.38
ax.bar(x - width/2, monthly_summary["inflows_inr"] / 1e5, width, label="Inflows (+)", color="#1B365D")
ax.bar(x + width/2, monthly_summary["outflows_inr"] / 1e5, width, label="Outflows (-)", color="#2B8A9E")
ax.set_title("Monthly Banking Cash Inflows vs. Outflows (2025)", fontsize=13, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(monthly_summary.index, rotation=45)
ax.set_ylabel("Amount (INR Lakhs)")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "monthly_inflows_vs_outflows.png"), dpi=150)
plt.close()

# Chart 2: Channel Share Bar Chart
fig, ax = plt.subplots(figsize=(8, 4.5))
ch_sorted = channel_summary.sort_values("txn_count", ascending=True)
ax.barh(ch_sorted.index, ch_sorted["txn_count"], color="#1B365D")
ax.set_title("Completed Transactions by Channel", fontsize=13, fontweight="bold")
ax.set_xlabel("Transaction Count")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "transactions_by_channel.png"), dpi=150)
plt.close()

print("\nAnalysis complete. Summary CSVs and charts saved to python/outputs/.")
