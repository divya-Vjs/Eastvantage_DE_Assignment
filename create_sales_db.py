"""
create_db.py
============
Creates sales.db with sample data that mirrors the assignment test case:

  Customer 1 (age 21) → bought item x across 2 receipts → total x = 10
  Customer 2 (age 23) → bought x, y, z once each        → total 1 each
  Customer 3 (age 35) → bought item z across 2 receipts → total z = 2
  Customer 4 (age 16) → outside 18-35 range, excluded
  Customer 5 (age 42) → outside 18-35 range, excluded

Expected output:
  Customer;Age;Item;Quantity
  1;21;x;10
  2;23;x;1
  2;23;y;1
  2;23;z;1
  3;35;z;2
"""

import sqlite3
import os


def create_sales_db(db_path: str = "sales.db") -> None:
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    # ── Tables ────────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE Customer (
            customer_id INTEGER PRIMARY KEY,
            age         INTEGER
        )
    """)
    c.execute("""
        CREATE TABLE Sales (
            sales_id    INTEGER PRIMARY KEY,
            customer_id INTEGER,
            FOREIGN KEY (customer_id) REFERENCES Customer(customer_id)
        )
    """)
    c.execute("""
        CREATE TABLE Items (
            item_id   INTEGER PRIMARY KEY,
            item_name TEXT
        )
    """)
    c.execute("""
        CREATE TABLE Orders (
            order_id INTEGER PRIMARY KEY,
            sales_id INTEGER,
            item_id  INTEGER,
            quantity INTEGER,
            FOREIGN KEY (sales_id) REFERENCES Sales(sales_id),
            FOREIGN KEY (item_id)  REFERENCES Items(item_id)
        )
    """)

    # ── Customers ─────────────────────────────────────────────────────────────
    c.executemany("INSERT INTO Customer VALUES (?, ?)", [
        (1, 21),   # in range
        (2, 23),   # in range
        (3, 35),   # in range (boundary)
        (4, 16),   # excluded — too young
        (5, 42),   # excluded — too old
    ])

    # ── Sales (receipts) ──────────────────────────────────────────────────────
    c.executemany("INSERT INTO Sales VALUES (?, ?)", [
        (1, 1), (2, 1),   # customer 1 → 2 receipts
        (3, 2),            # customer 2 → 1 receipt
        (4, 3), (5, 3),   # customer 3 → 2 receipts
        (6, 4),            # customer 4 → excluded by age
        (7, 5),            # customer 5 → excluded by age
    ])

    # ── Items ─────────────────────────────────────────────────────────────────
    c.executemany("INSERT INTO Items VALUES (?, ?)", [
        (1, "x"), (2, "y"), (3, "z"),
    ])

    # ── Orders ────────────────────────────────────────────────────────────────
    # NULL quantity = item recorded on receipt but NOT purchased
    c.executemany("INSERT INTO Orders VALUES (?, ?, ?, ?)", [
        # Customer 1, Receipt 1: bought x=6, y and z not purchased
        (1,  1, 1, 6),
        (2,  1, 2, None),
        (3,  1, 3, None),
        # Customer 1, Receipt 2: bought x=4, y and z not purchased → total x = 10
        (4,  2, 1, 4),
        (5,  2, 2, None),
        (6,  2, 3, None),
        # Customer 2, Receipt 3: bought x=1, y=1, z=1
        (7,  3, 1, 1),
        (8,  3, 2, 1),
        (9,  3, 3, 1),
        # Customer 3, Receipt 4: bought z=1, x and y not purchased
        (10, 4, 1, None),
        (11, 4, 2, None),
        (12, 4, 3, 1),
        # Customer 3, Receipt 5: bought z=1, x and y not purchased → total z = 2
        (13, 5, 1, None),
        (14, 5, 2, None),
        (15, 5, 3, 1),
        # Customer 4 (age 16 — will be filtered out)
        (16, 6, 1, 5),
        (17, 6, 2, 3),
        # Customer 5 (age 42 — will be filtered out)
        (18, 7, 3, 7),
    ])

    conn.commit()
    conn.close()
    print(f"✓ {db_path} created successfully.")


if __name__ == "__main__":
    create_sales_db()