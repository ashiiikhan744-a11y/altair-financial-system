# =============================================================
# app.py
# Flask web application that displays the financial data.
# Provides two pages: Dashboard (summary) and Records (full table).
#
# Run command: python web/app.py
# Then open in browser: http://localhost:5000
# From another PC:      http://YOUR_VM_IP:5000
# =============================================================

import os
import sys

# Add the project root to Python path so config can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, render_template, request
import pyodbc
from config.settings import DB_CONN_STR

app = Flask(__name__)


def get_db():
    # Opens and returns a new connection to Azure SQL
    return pyodbc.connect(DB_CONN_STR)


# ── Page 1: Dashboard ─────────────────────────────────────────
@app.route("/")
def dashboard():
    # Shows summary totals and the 10 most recently loaded records
    conn   = get_db()
    cursor = conn.cursor()

    # Get total row count and total amount for the summary cards
    cursor.execute("SELECT COUNT(*), ISNULL(SUM(amount), 0) FROM financial_records")
    total_count, total_amount = cursor.fetchone()

    # Get the 10 rows that were most recently inserted
    cursor.execute("""
        SELECT TOP 10 record_date, description, amount, category, status, loaded_at
        FROM financial_records
        ORDER BY loaded_at DESC
    """)
    recent = cursor.fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        total_count  = total_count,
        total_amount = total_amount,
        recent       = recent,
    )


# ── Page 2: All Records with Search ───────────────────────────
@app.route("/records")
def records():
    # Shows all records in a table with optional search filter
    search = request.args.get("q", "").strip()

    conn   = get_db()
    cursor = conn.cursor()

    if search:
        # Filter by description when a search term is provided
        cursor.execute("""
            SELECT record_date, description, amount, category, status, loaded_at
            FROM financial_records
            WHERE description LIKE ?
            ORDER BY record_date DESC
        """, "%" + search + "%")
    else:
        # Return all records when no search term is provided
        cursor.execute("""
            SELECT record_date, description, amount, category, status, loaded_at
            FROM financial_records
            ORDER BY record_date DESC
        """)

    rows = cursor.fetchall()
    conn.close()

    return render_template("records.html", rows=rows, search=search)


# ── Start the server ──────────────────────────────────────────
if __name__ == "__main__":
    # host 0.0.0.0 makes the app accessible from outside the VM
    app.run(host="0.0.0.0", port=5000, debug=True)
