#!/usr/bin/env python3
import sqlite3
import pandas as pd
from pathlib import Path

DATA_CSV = Path("data/sales.csv")
DB_PATH = Path("database/sales.db")
TABLE = "orders"

def initialize_db():
    if not DATA_CSV.exists():
        raise FileNotFoundError(f"CSV not found at {DATA_CSV.resolve()}")

    df = pd.read_csv(DATA_CSV, parse_dates=["order_date"])

    expected_cols = {
        "order_id","order_date","customer","product","category",
        "quantity","unit_price","revenue","region"
    }
    missing = expected_cols - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing columns: {missing}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(f"DROP TABLE IF EXISTS {TABLE}")
        conn.commit()

        df.to_sql(TABLE, conn, index=False)

        cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{TABLE}_order_date ON {TABLE}(order_date)")
        cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{TABLE}_category ON {TABLE}(category)")
        cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{TABLE}_region ON {TABLE}(region)")
        cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{TABLE}_product ON {TABLE}(product)")
        conn.commit()

        count = cur.execute(f"SELECT COUNT(*) FROM {TABLE}").fetchone()[0]
        print(f"Initialized database at {DB_PATH} with {count} rows in table '{TABLE}'.")

if __name__ == "__main__":
    initialize_db()

