
import pandas as pd
import sqlite3
import logging
from pathlib import Path
from contextlib import closing

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

logging.basicConfig(
    filename=BASE_DIR / "ingestion.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# 1. Read relational database
def read_database():
    database = DATA_DIR / "source.db"

    if not database.is_file():
        raise FileNotFoundError(database)

    with closing(sqlite3.connect(database)) as conn:
        customers = pd.read_sql_query(
            "SELECT * FROM customers", conn
        )
        orders = pd.read_sql_query(
            "SELECT * FROM orders", conn
        )
        payments = pd.read_sql_query(
            "SELECT * FROM payments", conn
        )

    logging.info("SQLite data loaded successfully")
    return customers, orders, payments


# 2. Read CSV files
def read_csv_files():
    products = pd.read_csv(
        DATA_DIR / "products.csv"
    )
    categories = pd.read_csv(
        DATA_DIR / "categories.csv"
    )

    logging.info("CSV files loaded successfully")
    return products, categories


# 3. Read JSON file
def read_json_file():
    events = pd.read_json(
        DATA_DIR / "clickstream.json"
    )

    logging.info("JSON data loaded successfully")
    return events


# 4. Run data ingestion
def ingest_data():
    try:
        customers, orders, payments = read_database()
        products, categories = read_csv_files()
        events = read_json_file()

        datasets = {
            "customers": customers,
            "orders": orders,
            "payments": payments,
            "products": products,
            "categories": categories,
            "clickstream": events
        }

        for name, data in datasets.items():
            logging.info(
                "%s: %s records", name, len(data)
            )
            print(f"{name}: {len(data)} records")

        logging.info("Data ingestion completed")
        print("Data ingestion completed successfully!")

        return datasets

    except Exception:
        logging.exception("Data ingestion failed")
        raise


if __name__ == "__main__":
    ingest_data()
