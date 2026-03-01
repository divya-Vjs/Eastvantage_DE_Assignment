"""
Eastvantage Data Engineer Assignment
=====================================
Extracts total quantities of each item bought per customer aged 18-35,
using two approaches: pure SQL and Pandas.
Output is saved as a semicolon-delimited CSV.
"""

import sqlite3
import pandas as pd
import os

# Configuration

DB_PATH = "sales.db"
OUTPUT_SQL = "output_sql.csv"
OUTPUT_PANDAS = "output_pandas.csv"
AGE_MIN = 18
AGE_MAX = 35


#  Database Utilities
def get_connection(db_path: str) -> sqlite3.Connection:
    """Open and return a SQLite connection."""
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database file not found: {db_path}")
    return sqlite3.connect(db_path)


def save_to_csv(df: pd.DataFrame, filepath: str) -> None:
    """Save a DataFrame to a semicolon-delimited CSV."""
    df.to_csv(filepath, sep=";", index=False)
    print(f"  Saved to: {filepath}")


# ─── Solution 1: Pure SQL ─────────────────────────────────────────────────────

SQL_QUERY = """
    SELECT
        c.customer_id  AS Customer,
        c.age          AS Age,
        i.item_name    AS Item,
        CAST(SUM(o.quantity) AS INTEGER) AS Quantity
    FROM Customer c
    JOIN Sales    s ON s.customer_id = c.customer_id
    JOIN Orders   o ON o.sales_id    = s.sales_id
    JOIN Items    i ON i.item_id     = o.item_id
    WHERE c.age BETWEEN :age_min AND :age_max
      AND o.quantity IS NOT NULL
    GROUP BY c.customer_id, c.age, i.item_name
    HAVING SUM(o.quantity) > 0
    ORDER BY c.customer_id, i.item_name
"""


def solution_sql(db_path: str, output_path: str) -> pd.DataFrame:
    """
    Solution 1 – Pure SQL.
    Joins all four tables, filters by age range, sums quantities per
    customer/item, omits zero totals and NULLs via HAVING and WHERE.
    """
    print("\n[Solution 1] Running pure SQL approach...")
    try:
        with get_connection(db_path) as conn:
            df = pd.read_sql_query(
                SQL_QUERY,
                conn,
                params={"age_min": AGE_MIN, "age_max": AGE_MAX},
            )
        save_to_csv(df, output_path)
        print(df.to_string(index=False))
        return df
    except Exception as exc:
        print(f"  SQL solution failed: {exc}")
        raise


# ─── Solution 2: Pandas ───────────────────────────────────────────────────────

def load_tables(conn: sqlite3.Connection) -> dict:
    """Load all four tables into DataFrames."""
    return {
        "customer": pd.read_sql_query("SELECT * FROM Customer", conn),
        "sales":    pd.read_sql_query("SELECT * FROM Sales",    conn),
        "orders":   pd.read_sql_query("SELECT * FROM Orders",   conn),
        "items":    pd.read_sql_query("SELECT * FROM Items",    conn),
    }


def solution_pandas(db_path: str, output_path: str) -> pd.DataFrame:
    """
    Solution 2 – Pandas.
    Loads each table individually, merges them in Python, applies age filter,
    drops NULL quantities, groups and sums, then omits zero totals.
    """
    print("\n[Solution 2] Running Pandas approach...")
    try:
        with get_connection(db_path) as conn:
            tables = load_tables(conn)

        customer = tables["customer"]
        sales    = tables["sales"]
        orders   = tables["orders"]
        items    = tables["items"]

        # 1. Filter customers by age range
        customers_in_range = customer[
            customer["age"].between(AGE_MIN, AGE_MAX)
        ]

        # 2. Merge: Customer → Sales → Orders → Items
        df = (
            customers_in_range
            .merge(sales,  on="customer_id")
            .merge(orders, on="sales_id")
            .merge(items,  on="item_id")
        )

        # 3. Drop rows where quantity is NULL (not purchased)
        df = df.dropna(subset=["quantity"])

        # 4. Group and sum quantities per customer/item
        df = (
            df.groupby(["customer_id", "age", "item_name"], as_index=False)
              .agg(Quantity=("quantity", "sum"))
        )

        # 5. Remove items with total quantity == 0
        df = df[df["Quantity"] > 0]

        # 6. Cast to integer (no decimals)
        df["Quantity"] = df["Quantity"].astype(int)

        # 7. Rename and reorder columns to match expected output
        df = df.rename(columns={
            "customer_id": "Customer",
            "age":         "Age",
            "item_name":   "Item",
        })[["Customer", "Age", "Item", "Quantity"]]

        df = df.sort_values(["Customer", "Item"]).reset_index(drop=True)

        save_to_csv(df, output_path)
        print(df.to_string(index=False))
        return df
    except Exception as exc:
        print(f"  Pandas solution failed: {exc}")
        raise


# ─── Validation ───────────────────────────────────────────────────────────────

def validate_outputs(df_sql: pd.DataFrame, df_pandas: pd.DataFrame) -> None:
    """Confirm both solutions produce identical results."""
    print("\n[Validation] Comparing SQL vs Pandas output...")
    df_sql    = df_sql.reset_index(drop=True)
    df_pandas = df_pandas.reset_index(drop=True)
    if df_sql.equals(df_pandas):
        print("  Both solutions produce identical output.")
    else:
        print("  Outputs differ! Review both DataFrames.")
        print("SQL:\n", df_sql)
        print("Pandas:\n", df_pandas)


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    print("=" * 50)
    print("  Eastvantage – Data Engineer Assignment")
    print("=" * 50)

    df_sql    = solution_sql(DB_PATH, OUTPUT_SQL)
    df_pandas = solution_pandas(DB_PATH, OUTPUT_PANDAS)
    validate_outputs(df_sql, df_pandas)

    print("\nDone.")


if __name__ == "__main__":
    main()