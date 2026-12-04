
import schedule
import time
import logging
from pathlib import Path

from pipeline import run_pipeline


# Configuration
BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=BASE_DIR / "scheduler.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Scheduled Job
def scheduled_pipeline():

    print("\nRunning scheduled ETL pipeline...")

    try:
        run_pipeline()
        logging.info("Scheduled pipeline completed successfully")

    except Exception:
        logging.exception("Scheduled pipeline failed")


# Schedule pipeline every day at 08:00 AM
schedule.every().day.at("08:00").do(scheduled_pipeline)


# Main Scheduler
if __name__ == "__main__":

    print("ETL Scheduler Started")
    print("Pipeline scheduled daily at 08:00 AM")

    while True:
        schedule.run_pending()
        time.sleep(60)
