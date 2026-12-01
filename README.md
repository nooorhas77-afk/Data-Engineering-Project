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