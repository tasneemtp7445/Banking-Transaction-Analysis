# Power BI Dashboard Blueprint — Banking Transaction Analysis

## 1. Data Model & Relationships
1. Import `data/cleaned/customers_cleaned.csv` as **`Customers`**.
2. Import `data/cleaned/transactions_cleaned.csv` as **`Transactions`**.
3. Create a **Calendar Date Table** (`DateTable`) spanning `2025-01-01` to `2025-12-31`.
4. Configure Relationships in **Model View**:
   - `Customers[customer_id]` (1) ---> (*) `Transactions[customer_id]` (Single-direction filter)
   - `DateTable[Date]` (1) ---> (*) `Transactions[transaction_date]` (Single-direction filter)

---

## 2. Core DAX Measures (Copy-Paste Ready)

```dax
// 1. Total Completed Transactions
Total Transactions = 
CALCULATE(
    COUNTROWS(Transactions),
    Transactions[status] = "Completed"
)

// 2. Gross Transaction Value (Absolute Volume)
Gross Transaction Value = 
CALCULATE(
    SUMX(Transactions, ABS(Transactions[amount])),
    Transactions[status] = "Completed"
)

// 3. Net Cash Flow (Respecting + Inflow / - Outflow Sign Convention)
Net Cash Flow = 
CALCULATE(
    SUM(Transactions[amount]),
    Transactions[status] = "Completed"
)

// 4. Total Inflows (Deposits & Incoming Transfers)
Total Inflows = 
CALCULATE(
    SUM(Transactions[amount]),
    Transactions[status] = "Completed",
    Transactions[amount] > 0
)

// 5. Total Outflows (Withdrawals, Outgoing Transfers, Bills, POS)
Total Outflows = 
CALCULATE(
    SUMX(Transactions, ABS(Transactions[amount])),
    Transactions[status] = "Completed",
    Transactions[amount] < 0
)

// 6. Active Transacting Customers
Active Customers = 
CALCULATE(
    DISTINCTCOUNT(Transactions[customer_id]),
    Transactions[status] = "Completed"
)

// 7. Average Transactions per Active Customer
Avg Txns per Customer = 
DIVIDE([Total Transactions], [Active Customers], 0)
```

---

## 3. Recommended Dashboard Layout (5 Required Sections)

| Dashboard Section | Visual Type | Fields / Measures |
| :--- | :--- | :--- |
| **1. Banking Overview (Top KPI Cards)** | Multi-Card Banner | `Total Transactions`, `Gross Transaction Value`, `Net Cash Flow`, `Active Customers` |
| **2. Transaction Analysis** | Clustered Bar / Donut Chart | Axis: `Transactions[transaction_type]` \| Values: `Total Inflows`, `Total Outflows`, `Total Transactions` |
| **3. Customer Behaviour** | Matrix & Scatter / Bar Visual | Axis: `Customers[account_type]` & `Customers[customer_segment]` \| Values: `Avg Txns per Customer`, `Gross Transaction Value` |
| **4. Time Analysis** | Line & Clustered Column Chart | X-Axis: `DateTable[Month]` \| Column: `Gross Transaction Value` \| Line: `Total Transactions` |
| **5. Channel Analysis** | Horizontal Bar Chart + Slicer | Axis: `Transactions[channel]` \| Values: `Total Transactions`, `% of Grand Total` |

---

## 4. Recommended Slicers (Left / Top Filter Bar)
- `DateTable[Month]` (Dropdown / Tile Slicer)
- `Customers[account_type]` (Savings, Current, Salary, NRI)
- `Transactions[channel]` (UPI, Mobile App, Online Banking, ATM, POS Terminal, Branch)
- `Customers[city]`
