# Banking Transaction Analysis (BFSI Domain)

![Domain](https://img.shields.io/badge/Domain-BFSI%20%2F%20Retail%20Banking-1B365D)
![Tools](https://img.shields.io/badge/Stack-Excel%20%7C%20MySQL%20%7C%20Power%20BI%20%7C%20Python-2B8A9E)

## Business Problem
How can a retail bank understand customer transaction behavior, monitor cash inflows versus outflows across digital and physical channels, and flag unusual financial activity for operational review?

---

## Dashboard Preview
![Banking Transaction Performance Overview Dashboard](images/dashboard_screenshot.png)

---
## Repository Structure

```text
Banking_Transaction_Analysis/
├── data/
│   ├── raw/
│   │   ├── customers_raw.csv              # 250 synthetic retail banking customer profiles
│   │   └── transactions_raw.csv           # 3,512 raw transaction records (includes duplicates & nulls for cleaning)
│   └── cleaned/
│       ├── customers_cleaned.csv          # Standardized customer master table
│       └── transactions_cleaned.csv       # Deduplicated & validated 3,500 transaction records
├── excel/
│   └── Banking_Transaction_Analysis.xlsx  # Data quality audit log, Pivot summaries, and embedded charts
├── sql/
│   ├── 01_schema_setup.sql                # MySQL DDL schema with Primary/Foreign Keys & Indexes
│   └── 02_analytical_queries.sql          # SQL queries for volume, inflows/outflows, trends, & top customers
├── python/
│   ├── banking_transaction_analysis.py    # Pandas EDA, behavioral summaries & IQR/Z-score anomaly flagging
│   └── outputs/                           # Generated summary CSVs and charts
├── powerbi/
│   └── PowerBI_Dashboard_Guide_and_DAX.md # Star-schema modeling guide, DAX measures & visual layout
├── requirements.txt
└── README.md
```

---

## Dataset & Sign Convention
To protect customer privacy while maintaining realistic retail banking distributions, this project uses a synthetic relational dataset (`customers` linked to `transactions` via `customer_id`):
- **Customers (`250` records):** `customer_id`, `full_name`, `age`, `gender`, `city`, `account_type` (Savings, Current, Salary, NRI), `customer_segment`, `account_open_date`, `opening_balance_inr`.
- **Transactions (`3,500` cleaned records across FY 2025):** `transaction_id`, `customer_id`, `transaction_date`, `transaction_type`, `channel`, `account_type`, `amount`, `currency`, `status`.
- **Sign Convention:**
  - **Positive (`+`) amounts:** Money flowing **IN** (`Deposit`, incoming `Transfer`).
  - **Negative (`-`) amounts:** Money flowing **OUT** (`Withdrawal`, outgoing `Transfer`, `Bill Payment`, `POS Purchase`).

---

## End-to-End Implementation Workflow

### Step 1: Data Cleaning & Pivot Analysis (Excel)
- **File:** `excel/Banking_Transaction_Analysis.xlsx`
- Audited `transactions_raw.csv` to identify and remove **12 duplicate transaction IDs**, resolve **15 missing channel/amount records**, standardize timestamps (`YYYY-MM-DD HH:MM:SS`), and validate inflow/outflow signs.
- Built summary tables and charts covering **Monthly Trends**, **Transaction Types**, **Account Types**, and **Channel Utilization**.

### Step 2: Relational Database & SQL Analytics (MySQL)
- **Files:** `sql/01_schema_setup.sql`, `sql/02_analytical_queries.sql`
- Created normalized `customers` and `transactions` tables joined via `customer_id` foreign key constraints.
- Wrote queries calculating completed transaction counts, gross volume vs. net cash flow, monthly inflow/outflow splits, channel shares, and top 10 most active customers.

### Step 3: Interactive Executive Dashboard (Power BI)
- **File:** `powerbi/PowerBI_Dashboard_Guide_and_DAX.md`
- Designed a star schema connecting `Customers` and a `DateTable` to `Transactions`.
- Built DAX measures (`Gross Transaction Value`, `Net Cash Flow`, `Total Inflows`, `Total Outflows`, `Active Customers`) across five dashboard sections: **Banking Overview**, **Transaction Analysis**, **Customer Behaviour**, **Time Analysis**, and **Channel Analysis**.

### Step 4: Exploratory Data Analysis & Outlier Flagging (Python / Pandas)
- **File:** `python/banking_transaction_analysis.py`
- Computed descriptive distributions across transaction types, channels, months, and customer segments.
- Applied **3x Interquartile Range (IQR)** and **Z-score (> 3.5)** statistical thresholds to flag unusual high-value transactions for operational investigation. *(Note: Labeled as statistical outlier review rather than validated fraud detection due to the absence of ground-truth fraud labels.)*

---

## How to Run the Python Analysis

```bash
pip install -r requirements.txt
cd python
python banking_transaction_analysis.py
```
