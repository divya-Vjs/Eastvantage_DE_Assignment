# Eastvantage – Data Engineer Assignment

## Overview

This project solves the Company XYZ promo-sales analysis task.  
It extracts the **total quantities of each item** bought per **customer aged 18–35**, omitting items with no purchases, and writes the results to a semicolon-delimited CSV.

Two approaches are provided inside `Solutions.py`:

| Approach | Description |
|----------|-------------|
| **Solution 1 – Pure SQL** | A single SQL query joining all four tables, filtering, grouping, and aggregating on the database side. |
| **Solution 2 – Pandas** | Each table is loaded into a DataFrame; merges, filters, and aggregations are done entirely in Python/Pandas. |

Both solutions produce identical output and are validated against each other at runtime.

---

## Database Schema

```
Customer          Sales             Orders            Items
──────────────    ──────────────    ──────────────    ──────────────
customer_id (PK)  sales_id   (PK)   order_id  (PK)   item_id   (PK)
age               customer_id (FK)  sales_id  (FK)   item_name
                                    item_id   (FK)
                                    quantity
```

> `quantity = NULL` means the item was recorded on the receipt but **not purchased**.

---

## Setup

**Requirements:** Python 3.8+

```bash
# 1. Clone / download the repository
git clone <repo-url>
cd eastvantage_assignment

# 2. (Optional) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the Script

```bash
python Solutions.py
```

This will:
1. Connect to `sales.db` (SQLite3, included in the repo as a demo database).
2. Run **Solution 1** (pure SQL) → saves `output_sql.csv`.
3. Run **Solution 2** (Pandas) → saves `output_pandas.csv`.
4. Validate that both outputs are identical.

---

## Expected Output Format

`output_sql.csv` / `output_pandas.csv`:

```
Customer;Age;Item;Quantity
1;21;x;10
2;23;x;1
2;23;y;1
2;23;z;1
3;35;z;2
```

---

## Key Design Decisions

- **NULL = not purchased**: Rows where `quantity IS NULL` are excluded before aggregation.
- **Zero totals omitted**: `HAVING SUM(quantity) > 0` (SQL) and `df[df["Quantity"] > 0]` (Pandas).
- **Integer quantities**: `CAST(... AS INTEGER)` in SQL; `.astype(int)` in Pandas.
- **Age boundary inclusive**: `BETWEEN 18 AND 35` (both 18 and 35 are included).
- **Modular code**: Separate functions for DB connection, table loading, each solution, validation, and CSV writing.
- **Error handling**: All DB and file operations are wrapped in `try/except` blocks.

---

## File Structure

```
eastvantage_assignment/
├── solution.py          # Main script (both solutions)
├── sales.db             # SQLite3 demo database
├── output_sql.csv       # Output from Solution 1 (generated on run)
├── output_pandas.csv    # Output from Solution 2 (generated on run)
└── README.md
```
