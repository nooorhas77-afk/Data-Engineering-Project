
import logging
from pathlib import Path

from transformation import transform_data
from security import secure_data
from storage import save_data
from warehouse import create_warehouse

# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=BASE_DIR / "pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# Main ETL Pipeline
# --------------------------------------------------

def run_pipeline():

    try:
        print("\nStarting ETL Pipeline...")

        logging.info("ETL Pipeline started")

        # Step 1: Data Transformation
        print("\nStep 1: Data Transformation")

        final_data = transform_data()

        logging.info("Transformation completed")

        # Step 2: Data Security
        print("\nStep 2: Data Security")

        secured_data = secure_data(final_data)

        logging.info("Security completed")

        # Step 3: Data Storage
        print("\nStep 3: Data Storage")

        output_file = save_data(secured_data)

        logging.info("Storage completed")
        # Step 4: Data Warehouse
        print("\nStep 4: Data Warehouse")

        create_warehouse()

        logging.info("Warehouse completed")
        print("\nETL Pipeline Completed Successfully!")
        print(f"Output file: {output_file}")

        return output_file

    except Exception as error:

        logging.exception("ETL Pipeline failed")

        print(f"\nPipeline Failed: {error}")

        raise


# --------------------------------------------------
# Run Pipeline
# --------------------------------------------------

if __name__ == "__main__":
    run_pipeline()
