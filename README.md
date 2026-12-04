# Luma Store – Data Engineering Project

## Project Overview

Luma Store is a virtual Saudi online store specializing in cosmetics, skincare, perfumes, haircare, and bodycare products.

The project aims to build an end-to-end data pipeline to process and analyze e-commerce data.

## Phase 1: Data Ingestion and Generation

Synthetic data was generated using Python to simulate realistic e-commerce operations.

### Data Sources

| Source | Data | Records |
|---|---|---:|
| SQLite | Customers | 200 |
| SQLite | Orders | 1010 |
| SQLite | Payments | 1000 |
| CSV | Products | 100 |
| CSV | Categories | 5 |
| JSON | Clickstream Events | 3000 |

### Data Quality

Missing values and duplicate orders were intentionally introduced to support the data cleaning phase.

All customer information and payment details are fictional.

### Tools and Technologies

- Python
- Pandas
- SQLite
- JSON
- CSV
- GitHub

### Error Logging

The ingestion process uses Python logging to record successful operations and errors in the ingestion.log file.

### How to Run

1. Install the required libraries using `python -m pip install -r requirements.txt`.
2. Run `python generate_data.py`.
3. Run `python ingestion.py`.

The generated datasets are stored in the data folder.

Phase 4: Data Warehouse and Visualization

Data Warehouse

An analytical data warehouse was implemented using SQLite to store processed data and support business intelligence and decision-making.

* Loaded 1,000 cleaned sales records from compressed Parquet files.
* Excluded sensitive customer information.
* Created SQL queries for business analytics.
* Integrated warehouse creation into the automated ETL pipeline.

Interactive Dashboard

An interactive dashboard was developed using Streamlit and Plotly to visualize business performance.

The dashboard includes:

* Total revenue, orders, and customers.
* Daily revenue trends.
* Top-selling product categories.
* Revenue by region.
* Visitor conversion rate.
* Interactive filters by region, product category, and date range.

The 100% conversion rate reflects the characteristics of the synthetic dataset, in which all recorded visitors have purchase records.

Project Files

File	Description
warehouse.py	Creates the analytical data warehouse
warehouse.db	Generated SQLite data warehouse
queries.sql	Business analytics SQL queries
dashboard.py	Interactive analytics dashboard

How to Run the Dashboard

After installing the required libraries and preparing the source data, run:

python pipeline.py
python -m streamlit run dashboard.py
