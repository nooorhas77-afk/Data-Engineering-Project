
import pandas as pd
import sqlite3
import json
import random
import os
from datetime import datetime, timedelta

random.seed(42)
os.makedirs("data", exist_ok=True)

# 1. Customers
customers = []

for i in range(1, 201):
    customers.append({
        "customer_id": i,
        "customer_name": f"Customer_{i}",
        "email": f"customer{i}@example.com",
        "region": random.choice([
            "Central", "Western", "Eastern",
            "Northern", "Southern"
        ])
    })

customers_df = pd.DataFrame(customers)

# 2. Product categories
categories = pd.DataFrame({
    "category_id": [1, 2, 3, 4, 5],
    "category_name": [
        "Makeup",
        "Skincare",
        "Perfumes",
        "Haircare",
        "Bodycare"
    ]
})

# 3. Product catalog
catalog = {
    1: ["Lipstick", "Foundation", "Mascara",
        "Blush", "Concealer"],
    2: ["Cleanser", "Moisturizer", "Sunscreen",
        "Face Serum", "Toner"],
    3: ["Vanilla Perfume", "Rose Perfume",
        "Oud Perfume", "Musk Perfume",
        "Amber Perfume"],
    4: ["Shampoo", "Conditioner", "Hair Mask",
        "Hair Oil", "Hair Serum"],
    5: ["Body Lotion", "Body Scrub",
        "Shower Gel", "Hand Cream", "Body Mist"]
}

price_ranges = {
    1: (25, 180),
    2: (30, 250),
    3: (80, 450),
    4: (25, 160),
    5: (20, 120)
}

products = []
product_id = 1

for category_id, names in catalog.items():
    for name in names:
        for version in ["Classic", "Premium",
                        "Deluxe", "Essential"]:

            low, high = price_ranges[category_id]

            products.append({
                "product_id": product_id,
                "product_name": f"{name} - {version}",
                "category_id": category_id,
                "price": round(random.uniform(low, high), 2)
            })

            product_id += 1

products_df = pd.DataFrame(products)

# 4. Orders and payments
orders = []
payments = []

for i in range(1, 1001):
    product = random.choice(products)
    quantity = random.randint(1, 5)
    total = round(product["price"] * quantity, 2)

    order_date = datetime(2026, 1, 1) + timedelta(
        days=random.randint(0, 180)
    )

    orders.append({
        "order_id": i,
        "customer_id": random.randint(1, 200),
        "product_id": product["product_id"],
        "quantity": quantity,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "total_amount": total
    })

    method = random.choice([
        "Credit Card", "Mada", "Cash"
    ])

    payments.append({
        "payment_id": i,
        "order_id": i,
        "payment_method": method,
        "payment_amount": total,
        "credit_card": (
            f"TEST-CARD-{i:04d}"
            if method != "Cash" else None
        )
    })

orders_df = pd.DataFrame(orders)
payments_df = pd.DataFrame(payments)

# 5. Intentional data quality issues
customers_df.loc[5, "email"] = None
customers_df.loc[10, "region"] = None

orders_df = pd.concat([
    orders_df,
    orders_df.iloc[:10]
], ignore_index=True)

# 6. SQLite database
with sqlite3.connect("data/source.db") as conn:
    customers_df.to_sql(
        "customers", conn,
        if_exists="replace", index=False
    )

    orders_df.to_sql(
        "orders", conn,
        if_exists="replace", index=False
    )

    payments_df.to_sql(
        "payments", conn,
        if_exists="replace", index=False
    )

# 7. CSV files
products_df.to_csv(
    "data/products.csv", index=False
)

categories.to_csv(
    "data/categories.csv", index=False
)

# 8. Clickstream events
events = []

for i in range(1, 3001):
    event_date = datetime(2026, 1, 1) + timedelta(
        days=random.randint(0, 180),
        seconds=random.randint(0, 86399)
    )

    events.append({
        "event_id": i,
        "customer_id": random.randint(1, 200),
        "product_id": random.randint(1, 100),
        "event_type": random.choice([
            "view", "click", "add_to_cart"
        ]),
        "timestamp": event_date.isoformat()
    })

# 9. JSON file
with open("data/clickstream.json", "w") as file:
    json.dump(events, file, indent=4)

# 10. Results
print("Luma Store - Data generated successfully!")
print("Customers:", len(customers_df))
print("Orders:", len(orders_df))
print("Payments:", len(payments_df))
print("Products:", len(products_df))
print("Categories:", len(categories))
print("Clickstream events:", len(events))
