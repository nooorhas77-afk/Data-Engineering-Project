import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

PARQUET_PATH = BASE_DIR / "data/parquet/data_compressed.parquet"
DB_PATH = BASE_DIR / "warehouse.db"


def create_warehouse():

    # Read processed data
    df = pd.read_parquet(PARQUET_PATH)

    # Remove unnecessary personal information
    df = df.drop(columns=["customer_name", "email", "credit_card"])

    # Create the SQLite data warehouse
    with sqlite3.connect(DB_PATH) as conn:

        # Store processed data
        df.to_sql(
            "sales",
            conn,
            if_exists="replace",
            index=False
        )
        # Load unique visitors
        visitors = pd.read_json(
            BASE_DIR / "data/clickstream.json"
        )

        visitors = visitors[["customer_id"]].dropna()
        visitors = visitors.drop_duplicates()

        # Store visitors in the warehouse
        visitors.to_sql(
            "visitors",
            conn,
            if_exists="replace",
            index=False
        )
    print("Data warehouse created successfully.")
    print(f"Total records: {len(df)}")


if __name__ == "__main__":
    create_warehouse()