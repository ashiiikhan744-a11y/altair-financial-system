# =============================================================
# settings.py
# Central configuration file for the entire project.
# IMPORTANT: Replace all REPLACE_WITH values before running.
# =============================================================

# ── Email Account Settings (Office 365 IMAP) ──────────────────
# The shared inbox that receives the Excel file attachments
EMAIL_HOST = "outlook.office365.com"
EMAIL_PORT = 993
EMAIL_USER = "Financialopsdsrs@altairenergyservices.com"
EMAIL_PASS = "REPLACE_WITH_EMAIL_PASSWORD"

# ── Azure SQL Database Settings ───────────────────────────────
# Get these values from Azure Portal > SQL Database > Connection Strings
DB_SERVER = "REPLACE_WITH_SERVER.database.windows.net"
DB_NAME   = "FinancialOpsDB"
DB_USER   = "REPLACE_WITH_DB_USERNAME"
DB_PASS   = "REPLACE_WITH_DB_PASSWORD"

# Full ODBC connection string built automatically from the values above
DB_CONN_STR = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=" + DB_SERVER + ";"
    "DATABASE=" + DB_NAME + ";"
    "UID=" + DB_USER + ";"
    "PWD=" + DB_PASS + ";"
    "Encrypt=yes;TrustServerCertificate=no;"
)

# ── Scheduler Settings ────────────────────────────────────────
# Number of hours between each automatic email check
CHECK_INTERVAL_HOURS = 4

# ── Download Folder ───────────────────────────────────────────
# Folder where downloaded Excel attachments are saved temporarily
DOWNLOAD_FOLDER = "downloads"
