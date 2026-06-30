# =============================================================
# load_excel.py
# Reads a downloaded .xlsx file and inserts all rows into the
# financial_records table in Azure SQL Database.
#
# IMPORTANT: Update the column_map dictionary below to match
# the actual column header names in Dave's Excel file.
# =============================================================

import pandas as pd
import pyodbc
import os
import sys

# Add the project root to Python path so config can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config.settings import DB_CONN_STR


def load_excel_to_db(filepath):
    print("[LOADER] Reading file: " + filepath)

    # Read the Excel file into a pandas DataFrame
    df = pd.read_excel(filepath, engine="openpyxl")
    print("[LOADER] Rows found in Excel: " + str(len(df)))

    # ── COLUMN MAPPING ────────────────────────────────────────
    # Left side  = exact header names from Dave's Excel file
    # Right side = column names in the Azure SQL database table
    # Update the LEFT side once you have the real Excel file
    column_map = {
        "Date":        "record_date",
        "Description": "description",
        "Amount":      "amount",
        "Category":    "category",
        "Status":      "status",
    }
    df = df.rename(columns=column_map)

    # Keep only the columns that exist in both the Excel and the database
    required = ["record_date", "description", "amount", "category", "status"]
    available = [c for c in required if c in df.columns]
    df = df[available]

    # Remove rows that are completely empty
    df = df.dropna(how="all")
    print("[LOADER] Valid rows after cleanup: " + str(len(df)))

    if len(df) == 0:
        print("[LOADER] No rows to insert. Check column_map in load_excel.py.")
        return 0

    # Connect to the Azure SQL database
    print("[LOADER] Connecting to Azure SQL...")
    conn   = pyodbc.connect(DB_CONN_STR)
    cursor = conn.cursor()

    inserted = 0
    errors   = 0

    for index, row in df.iterrows():
        try:
            cursor.execute(
                "INSERT INTO financial_records (record_date, description, amount, category, status) VALUES (?, ?, ?, ?, ?)",
                row.get("record_date"),
                row.get("description"),
                row.get("amount"),
                row.get("category"),
                row.get("status"),
            )
            inserted += 1
        except Exception as e:
            # Log bad rows but continue inserting the rest
            print("[LOADER] Row " + str(index) + " skipped: " + str(e))
            errors += 1

    # Commit all inserts at once and close the connection
    conn.commit()
    conn.close()
    print("[LOADER] Done. " + str(inserted) + " rows inserted, " + str(errors) + " errors.")
    return inserted


# Run directly to test loading a file manually:
# python data_loader/load_excel.py
if __name__ == "__main__":
    test_file = os.path.join("downloads", "sample.xlsx")
    if os.path.exists(test_file):
        load_excel_to_db(test_file)
    else:
        print("[LOADER] Place a sample.xlsx in the downloads/ folder to test.")
