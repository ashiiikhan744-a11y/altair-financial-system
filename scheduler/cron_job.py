# =============================================================
# cron_job.py
# Automatic scheduler that runs the full pipeline on a timer.
# Pipeline: Check email -> Download Excel -> Load into Azure SQL
#
# Run command: python scheduler/cron_job.py
# Keep this running in a terminal window on the Azure VM.
# Press Ctrl+C to stop.
# =============================================================

import os
import sys
from datetime import datetime

# Add the project root to Python path so other modules can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from apscheduler.schedulers.blocking import BlockingScheduler
from email_scraper.fetch_email import fetch_latest_excel
from data_loader.load_excel import load_excel_to_db
from config.settings import CHECK_INTERVAL_HOURS


def run_pipeline():
    # Print a clear header so each run is easy to identify in the logs
    print("")
    print("=" * 55)
    print("PIPELINE STARTED: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 55)

    # Step 1: Connect to email and download any new Excel files
    print("\n[STEP 1] Checking email for new Excel attachments...")
    downloaded = fetch_latest_excel()

    if not downloaded:
        print("[STEP 1] No new files found. Nothing to load.")
    else:
        print("[STEP 1] " + str(len(downloaded)) + " file(s) downloaded.")

        # Step 2: Load each downloaded Excel file into Azure SQL
        print("\n[STEP 2] Loading data into Azure SQL...")
        for filepath in downloaded:
            print("[STEP 2] Processing: " + filepath)
            try:
                count = load_excel_to_db(filepath)
                print("[STEP 2] " + str(count) + " rows inserted from " + os.path.basename(filepath))
            except Exception as e:
                print("[STEP 2] Failed to load " + filepath + ": " + str(e))

    print("\nPIPELINE COMPLETE: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 55)


# Set up the automatic scheduler
scheduler = BlockingScheduler()

scheduler.add_job(
    func    = run_pipeline,
    trigger = "interval",
    hours   = CHECK_INTERVAL_HOURS,
    id      = "email_pipeline",
    name    = "Email to Azure SQL Pipeline",
)

if __name__ == "__main__":
    print("Scheduler started. Pipeline runs every " + str(CHECK_INTERVAL_HOURS) + " hour(s).")
    print("Press Ctrl+C to stop.\n")

    # Run the pipeline immediately on startup instead of waiting for first interval
    run_pipeline()

    # Then continue running automatically on the schedule
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\nScheduler stopped by user.")
