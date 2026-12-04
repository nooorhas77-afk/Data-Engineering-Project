import pandas as pd
import logging
from pathlib import Path
import os


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "data" / "parquet"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=BASE_DIR / "storage.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# 1. Calculate File Size
# --------------------------------------------------

def get_file_size(file_path):

    size_bytes = os.path.getsize(file_path)

    return size_bytes / 1024


# --------------------------------------------------
# 2. Save Uncompressed Parquet
# --------------------------------------------------

def save_uncompressed(df):

    file_path = OUTPUT_DIR / "data_uncompressed.parquet"

    df.to_parquet(
        file_path,
        engine="pyarrow",
        compression=None,
        index=False
    )

    logging.info("Uncompressed Parquet file created")

    return file_path


# --------------------------------------------------
# 3. Save Compressed Parquet
# --------------------------------------------------

def save_compressed(df):

    file_path = OUTPUT_DIR / "data_compressed.parquet"

    df.to_parquet(
        file_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    logging.info("Compressed Parquet file created")

    return file_path


# --------------------------------------------------
# 4. Compare Storage Performance
# --------------------------------------------------

def compare_file_sizes(uncompressed, compressed):

    original_size = get_file_size(uncompressed)
    compressed_size = get_file_size(compressed)

    reduction = (
        (original_size - compressed_size)
        / original_size
    ) * 100 if original_size else 0

    print("\nStorage Comparison")
    print("----------------------------")

    print(f"Uncompressed Size: {original_size:.2f} KB")
    print(f"Compressed Size: {compressed_size:.2f} KB")

    print(f"Storage Reduction: {reduction:.2f}%")

    logging.info(
        "Storage comparison completed. Reduction: %.2f%%",
        reduction
    )


# --------------------------------------------------
# 5. Main Storage Function
# --------------------------------------------------

def save_data(df):

    print("\nStarting Storage Process...")

    uncompressed = save_uncompressed(df)

    compressed = save_compressed(df)

    compare_file_sizes(
        uncompressed,
        compressed
    )

    print("\nParquet storage completed successfully!")

    return compressed


# --------------------------------------------------
# Run Storage Module
# --------------------------------------------------

if __name__ == "__main__":

    from transformation import transform_data
    from security import secure_data

    final_data = transform_data()

    secured_data = secure_data(final_data)

    save_data(secured_data)