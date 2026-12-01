
import pandas as pd
import logging
from pathlib import Path

from ingestion import ingest_data


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=BASE_DIR / "transformation.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# 1. Schema Validation
# --------------------------------------------------

def validate_schema(datasets):
    """
    Validate that all required datasets and columns exist.
    """

    required_columns = {
        "customers": [
            "customer_id",
            "customer_name",
            "email",
            "region"
        ],
        "orders": [
            "order_id",
            "customer_id",
            "product_id",
            "quantity",
            "order_date",
            "total_amount"
        ],
        "payments": [
            "payment_id",
            "order_id",
            "payment_method",
            "payment_amount",
            "credit_card"
        ],
        "products": [
            "product_id",
            "product_name",
            "category_id",
            "price"
        ],
        "categories": [
            "category_id",
            "category_name"
        ],
        "clickstream": [
            "event_id",
            "customer_id",
            "product_id",
            "event_type",
            "timestamp"
        ]
    }

    for dataset_name, columns in required_columns.items():

        if dataset_name not in datasets:
            raise ValueError(
                f"Missing dataset: {dataset_name}"
            )

        missing_columns = [
            column
            for column in columns
            if column not in datasets[dataset_name].columns
        ]

        if missing_columns:
            raise ValueError(
                f"{dataset_name} is missing columns: "
                f"{missing_columns}"
            )

    logging.info("Schema validation passed")
    return True


# --------------------------------------------------
# 2. Handle Missing Values
# --------------------------------------------------

def handle_missing_values(datasets):

    customers = datasets["customers"].copy()
    payments = datasets["payments"].copy()

    # Missing customer email
    customers["email"] = customers["email"].fillna(
        "unknown@example.com"
    )

    # Missing customer region
    customers["region"] = customers["region"].fillna(
        "Unknown"
    )

    # Missing credit card for Cash payments
    payments["credit_card"] = payments["credit_card"].fillna(
        "N/A"
    )

    datasets["customers"] = customers
    datasets["payments"] = payments

    logging.info("Missing values handled")

    return datasets


# --------------------------------------------------
# 3. Remove Duplicates
# --------------------------------------------------

def remove_duplicates(datasets):

    orders = datasets["orders"].copy()

    before = len(orders)

    orders = orders.drop_duplicates(
        subset=["order_id"],
        keep="first"
    )

    after = len(orders)

    removed = before - after

    logging.info(
        "Removed %s duplicate orders", removed
    )

    datasets["orders"] = orders

    return datasets


# --------------------------------------------------
# 4. Standardize Data Types
# --------------------------------------------------

def standardize_data_types(datasets):

    customers = datasets["customers"].copy()
    orders = datasets["orders"].copy()
    payments = datasets["payments"].copy()
    products = datasets["products"].copy()
    categories = datasets["categories"].copy()
    clickstream = datasets["clickstream"].copy()

    # IDs
    customers["customer_id"] = customers["customer_id"].astype(int)

    orders["order_id"] = orders["order_id"].astype(int)
    orders["customer_id"] = orders["customer_id"].astype(int)
    orders["product_id"] = orders["product_id"].astype(int)

    payments["payment_id"] = payments["payment_id"].astype(int)
    payments["order_id"] = payments["order_id"].astype(int)

    products["product_id"] = products["product_id"].astype(int)
    products["category_id"] = products["category_id"].astype(int)

    categories["category_id"] = categories["category_id"].astype(int)

    clickstream["event_id"] = clickstream["event_id"].astype(int)
    clickstream["customer_id"] = clickstream["customer_id"].astype(int)
    clickstream["product_id"] = clickstream["product_id"].astype(int)

    # Numeric values
    orders["quantity"] = pd.to_numeric(
        orders["quantity"],
        errors="coerce"
    )

    orders["total_amount"] = pd.to_numeric(
        orders["total_amount"],
        errors="coerce"
    )

    payments["payment_amount"] = pd.to_numeric(
        payments["payment_amount"],
        errors="coerce"
    )

    products["price"] = pd.to_numeric(
        products["price"],
        errors="coerce"
    )

    # Dates
    orders["order_date"] = pd.to_datetime(
        orders["order_date"],
        errors="coerce"
    )

    clickstream["timestamp"] = pd.to_datetime(
        clickstream["timestamp"],
        errors="coerce"
    )

    datasets["customers"] = customers
    datasets["orders"] = orders
    datasets["payments"] = payments
    datasets["products"] = products
    datasets["categories"] = categories
    datasets["clickstream"] = clickstream

    logging.info("Data types standardized")

    return datasets


# --------------------------------------------------
# 5. Clean Inconsistent Values
# --------------------------------------------------

def clean_inconsistencies(datasets):

    customers = datasets["customers"].copy()
    payments = datasets["payments"].copy()
    clickstream = datasets["clickstream"].copy()

    # Standardize text columns
    customers["customer_name"] = (
        customers["customer_name"]
        .astype(str)
        .str.strip()
    )

    customers["email"] = (
        customers["email"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    customers["region"] = (
        customers["region"]
        .astype(str)
        .str.strip()
    )

    payments["payment_method"] = (
        payments["payment_method"]
        .astype(str)
        .str.strip()
    )

    clickstream["event_type"] = (
        clickstream["event_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    datasets["customers"] = customers
    datasets["payments"] = payments
    datasets["clickstream"] = clickstream

    logging.info("Inconsistent values cleaned")

    return datasets


# --------------------------------------------------
# 6. Aggregate Clickstream Activity
# --------------------------------------------------

def aggregate_clickstream(datasets):

    clickstream = datasets["clickstream"].copy()

    activity = (
        clickstream
        .groupby("customer_id")
        .agg(
            total_events=("event_id", "count"),
            views=("event_type", lambda x: (x == "view").sum()),
            clicks=("event_type", lambda x: (x == "click").sum()),
            add_to_cart=("event_type", lambda x: (x == "add_to_cart").sum())
        )
        .reset_index()
    )

    logging.info(
        "Clickstream activity aggregated"
    )

    return activity


# --------------------------------------------------
# 7. Merge Datasets
# --------------------------------------------------

def merge_datasets(datasets, activity):

    customers = datasets["customers"]
    orders = datasets["orders"]
    payments = datasets["payments"]
    products = datasets["products"]
    categories = datasets["categories"]

    # Orders + Customers
    merged = orders.merge(
        customers,
        on="customer_id",
        how="left"
    )

    # Orders + Products
    merged = merged.merge(
        products,
        on="product_id",
        how="left",
        suffixes=("_order", "_product")
    )

    # Products + Categories
    merged = merged.merge(
        categories,
        on="category_id",
        how="left"
    )

    # Orders + Payments
    merged = merged.merge(
        payments,
        on="order_id",
        how="left"
    )

    # Customer + Clickstream activity
    merged = merged.merge(
        activity,
        on="customer_id",
        how="left"
    )

    # Customers without clickstream events
    activity_columns = [
        "total_events",
        "views",
        "clicks",
        "add_to_cart"
    ]

    merged[activity_columns] = (
        merged[activity_columns]
        .fillna(0)
        .astype(int)
    )

    logging.info(
        "All datasets merged successfully"
    )

    return merged


# --------------------------------------------------
# 8. Data Quality Validation
# --------------------------------------------------

def validate_data_quality(merged):

    checks = {}

    checks["empty_dataset"] = merged.empty

    checks["duplicate_order_ids"] = (
        merged["order_id"].duplicated().sum()
    )

    checks["missing_customer_ids"] = (
        merged["customer_id"].isna().sum()
    )

    checks["missing_product_ids"] = (
        merged["product_id"].isna().sum()
    )

    checks["missing_category_ids"] = (
        merged["category_id"].isna().sum()
    )

    checks["missing_order_dates"] = (
        merged["order_date"].isna().sum()
    )

    checks["missing_total_amount"] = (
        merged["total_amount"].isna().sum()
    )

    print("\nData Quality Report")
    print("-------------------")

    for check, value in checks.items():
        print(f"{check}: {value}")

    if checks["empty_dataset"]:
        raise ValueError("Final dataset is empty")

    if checks["duplicate_order_ids"] > 0:
        raise ValueError(
            "Duplicate order IDs found after transformation"
        )

    if checks["missing_customer_ids"] > 0:
        raise ValueError(
            "Missing customer IDs found"
        )

    if checks["missing_product_ids"] > 0:
        raise ValueError(
            "Missing product IDs found"
        )

    if checks["missing_category_ids"] > 0:
        raise ValueError(
            "Missing category IDs found"
        )

    if checks["missing_order_dates"] > 0:
        raise ValueError(
            "Invalid or missing order dates found"
        )

    if checks["missing_total_amount"] > 0:
        raise ValueError(
            "Missing total amounts found"
        )

    logging.info(
        "Data quality validation passed"
    )

    return True


# --------------------------------------------------
# 9. Main Transformation Pipeline
# --------------------------------------------------

def transform_data():

    print("Starting data transformation...")

    # Load raw data
    datasets = ingest_data()

    # Validate source schema
    validate_schema(datasets)

    # Clean data
    datasets = handle_missing_values(datasets)

    datasets = remove_duplicates(datasets)

    datasets = standardize_data_types(datasets)

    datasets = clean_inconsistencies(datasets)

    # Summarize user activity
    activity = aggregate_clickstream(datasets)

    # Merge all datasets
    merged = merge_datasets(
        datasets,
        activity
    )

    # Validate final result
    validate_data_quality(merged)

    print("\nTransformation completed successfully!")
    print(f"Final dataset shape: {merged.shape}")

    return merged


# --------------------------------------------------
# Run transformation
# --------------------------------------------------

if __name__ == "__main__":
    final_data = transform_data()

    print("\nFinal dataset preview:")
    print(final_data.head())