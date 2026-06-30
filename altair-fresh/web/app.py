# # =============================================================
# # app.py
# # Flask web application that displays the financial data.
# # Provides two pages: Dashboard (summary) and Records (full table).
# #
# # Run command: python web/app.py
# # Then open in browser: http://localhost:5000
# # From another PC:      http://YOUR_VM_IP:5000
# # =============================================================

# import os
# import sys

# # Add the project root to Python path so config can be imported
# sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# from flask import Flask, render_template, request
# import pyodbc
# from config.settings import DB_CONN_STR

# app = Flask(__name__)


# def get_db():
#     # Opens and returns a new connection to Azure SQL
#     return pyodbc.connect(DB_CONN_STR)


# # ── Page 1: Dashboard ─────────────────────────────────────────
# @app.route("/")
# def dashboard():
#     # Shows summary totals and the 10 most recently loaded records
#     conn   = get_db()
#     cursor = conn.cursor()

#     # Get total row count and total amount for the summary cards
#     cursor.execute("SELECT COUNT(*), ISNULL(SUM(amount), 0) FROM financial_records")
#     total_count, total_amount = cursor.fetchone()

#     # Get the 10 rows that were most recently inserted
#     cursor.execute("""
#         SELECT TOP 10 record_date, description, amount, category, status, loaded_at
#         FROM financial_records
#         ORDER BY loaded_at DESC
#     """)
#     recent = cursor.fetchall()
#     conn.close()

#     return render_template(
#         "dashboard.html",
#         total_count  = total_count,
#         total_amount = total_amount,
#         recent       = recent,
#     )


# # ── Page 2: All Records with Search ───────────────────────────
# @app.route("/records")
# def records():
#     # Shows all records in a table with optional search filter
#     search = request.args.get("q", "").strip()

#     conn   = get_db()
#     cursor = conn.cursor()

#     if search:
#         # Filter by description when a search term is provided
#         cursor.execute("""
#             SELECT record_date, description, amount, category, status, loaded_at
#             FROM financial_records
#             WHERE description LIKE ?
#             ORDER BY record_date DESC
#         """, "%" + search + "%")
#     else:
#         # Return all records when no search term is provided
#         cursor.execute("""
#             SELECT record_date, description, amount, category, status, loaded_at
#             FROM financial_records
#             ORDER BY record_date DESC
#         """)

#     rows = cursor.fetchall()
#     conn.close()

#     return render_template("records.html", rows=rows, search=search)


# # ── Start the server ──────────────────────────────────────────
# if __name__ == "__main__":
#     # host 0.0.0.0 makes the app accessible from outside the VM
#     app.run(host="0.0.0.0", port=5000, debug=True)



# =============================================================
# app.py
# Flask web application - Dashboard and Records pages.
# DEMO MODE: If database is not connected, shows sample data.
# Run: python web/app.py
# Open: http://localhost:5000
# =============================================================

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, render_template, request

app = Flask(__name__)

# Try to import database settings
# If pyodbc or ODBC driver is missing, demo mode is used instead
try:
    import pyodbc
    from config.settings import DB_CONN_STR
    DB_AVAILABLE = True
except Exception:
    DB_AVAILABLE = False

# Sample data shown when database is not connected yet
DEMO_DATA = [
    ("2026-06-01", "Invoice Payment - Client A",  15000.00, "Revenue",  "Paid"),
    ("2026-06-02", "Office Supplies",               320.50,  "Expense",  "Approved"),
    ("2026-06-03", "Electricity Bill",             1200.00,  "Expense",  "Pending"),
    ("2026-06-05", "Consulting Fee - Project X",  22000.00,  "Revenue",  "Paid"),
    ("2026-06-07", "Software Subscription",         499.00,  "Expense",  "Approved"),
    ("2026-06-08", "Invoice Payment - Client B",   8750.00,  "Revenue",  "Pending"),
    ("2026-06-10", "Fuel Reimbursement",             185.00,  "Expense",  "Paid"),
    ("2026-06-11", "Equipment Maintenance",         3400.00,  "Expense",  "Approved"),
    ("2026-06-12", "Invoice Payment - Client C",  31000.00,  "Revenue",  "Paid"),
    ("2026-06-13", "Staff Training",               2100.00,  "Expense",  "Pending"),
]


def get_db():
    return pyodbc.connect(DB_CONN_STR)


# ── Dashboard Page ─────────────────────────────────────────────
@app.route("/")
def dashboard():
    demo_mode = False

    if DB_AVAILABLE:
        try:
            conn   = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), ISNULL(SUM(amount), 0) FROM financial_records")
            total_count, total_amount = cursor.fetchone()
            cursor.execute("""
                SELECT TOP 10 record_date, description, amount, category, status, loaded_at
                FROM financial_records ORDER BY loaded_at DESC
            """)
            recent = cursor.fetchall()
            conn.close()
        except Exception:
            # Database connected but query failed - fall back to demo
            demo_mode    = True
            total_count  = len(DEMO_DATA)
            total_amount = sum(r[2] for r in DEMO_DATA)
            recent       = [r + ("2026-06-13 22:00:00",) for r in DEMO_DATA]
    else:
        # No database driver - use demo data
        demo_mode    = True
        total_count  = len(DEMO_DATA)
        total_amount = sum(r[2] for r in DEMO_DATA)
        recent       = [r + ("2026-06-13 22:00:00",) for r in DEMO_DATA]

    return render_template(
        "dashboard.html",
        total_count  = total_count,
        total_amount = total_amount,
        recent       = recent,
        demo_mode    = demo_mode,
    )


# ── Records Page ───────────────────────────────────────────────
@app.route("/records")
def records():
    search    = request.args.get("q", "").strip()
    demo_mode = False

    if DB_AVAILABLE:
        try:
            conn   = get_db()
            cursor = conn.cursor()
            if search:
                cursor.execute("""
                    SELECT record_date, description, amount, category, status, loaded_at
                    FROM financial_records WHERE description LIKE ?
                    ORDER BY record_date DESC
                """, "%" + search + "%")
            else:
                cursor.execute("""
                    SELECT record_date, description, amount, category, status, loaded_at
                    FROM financial_records ORDER BY record_date DESC
                """)
            rows = cursor.fetchall()
            conn.close()
        except Exception:
            demo_mode = True
            rows = [r + ("2026-06-13 22:00:00",) for r in DEMO_DATA]
    else:
        demo_mode = True
        rows = [r + ("2026-06-13 22:00:00",) for r in DEMO_DATA]
        if search:
            rows = [r for r in rows if search.lower() in r[1].lower()]

    return render_template("records.html", rows=rows, search=search, demo_mode=demo_mode)


if __name__ == "__main__":
    if not DB_AVAILABLE:
        print("WARNING: pyodbc or ODBC Driver not found. Running in DEMO MODE.")
        print("Install ODBC Driver 18 from: https://aka.ms/odbc18")
        print("")
    app.run(host="0.0.0.0", port=5000, debug=True)

# Note: Also add this CSS to web/static/style.css:
# .demo-banner {
#   background: #fff3cd;
#   border: 1px solid #ffc107;
#   color: #856404;
#   padding: 12px 20px;
#   border-radius: 8px;
#   margin-bottom: 20px;
#   font-weight: 600;
# }
