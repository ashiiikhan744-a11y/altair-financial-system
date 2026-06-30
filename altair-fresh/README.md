# Altair Financial Ops System

Automatically checks a shared email inbox for Excel file attachments,
loads the data into Azure SQL, and displays it through a web dashboard.

---

## How the System Works

```
Shared Email Inbox (Office 365)
         |
         |  Every 4 hours (automatic)
         v
  Excel (.xlsx) attachment downloaded
         |
         v
  Data inserted into Azure SQL Database
         |
         v
  Flask Web Dashboard (view in browser)
```

---

## Folder Structure

```
altair-financial-system/
|
|-- config/
|   |-- settings.py          <-- ALL credentials go here (edit this first)
|
|-- email_scraper/
|   |-- fetch_email.py       <-- Downloads Excel files from email inbox
|
|-- data_loader/
|   |-- load_excel.py        <-- Reads Excel and inserts rows into database
|
|-- database/
|   |-- schema.sql           <-- Run this ONCE in Azure SQL to create the table
|
|-- web/
|   |-- app.py               <-- Flask web server (run this for the dashboard)
|   |-- templates/           <-- HTML pages
|   |-- static/style.css     <-- Page styling
|
|-- scheduler/
|   |-- cron_job.py          <-- Runs the full pipeline automatically on a timer
|
|-- downloads/               <-- Excel files are saved here temporarily
|-- requirements.txt         <-- Python packages to install
```

---

## Setup Steps (Do These Once)

### Step 1 - Install Python Packages

Open PowerShell or Command Prompt in the project folder and run:

```
pip install -r requirements.txt
```

### Step 2 - Install the ODBC Driver for Azure SQL

Download and install Microsoft ODBC Driver 18 for SQL Server from:
https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

Choose the Windows x64 installer.

### Step 3 - Fill in Your Credentials

Open config/settings.py in Notepad and replace these values:

```
EMAIL_PASS   Replace with the shared email account password
DB_SERVER    Replace with your Azure SQL server name
             Example: myserver.database.windows.net
DB_NAME      Replace with your database name
DB_USER      Replace with your database username
DB_PASS      Replace with your database password
```

Azure SQL credentials are found in:
Azure Portal > SQL Database > Connection Strings

### Step 4 - Create the Database Table

1. Go to portal.azure.com
2. Open your SQL Database
3. Click Query Editor in the left menu
4. Paste the contents of database/schema.sql
5. Click Run
6. You should see: Table financial_records created successfully.

### Step 5 - Update Column Names (When Excel File Arrives)

When Dave sends a sample Excel file, open data_loader/load_excel.py
and update the column_map dictionary to match the real column headers.

Example - if the Excel file has columns named Trans Date, Narration, Value:

```python
column_map = {
    "Trans Date":  "record_date",
    "Narration":   "description",
    "Value":       "amount",
    "Category":    "category",
    "Status":      "status",
}
```

---

## How to Run

### Start the Web Dashboard

```
python web/app.py
```

Then open in a browser:
- From the same machine:   http://localhost:5000
- From another computer:   http://20.84.161.135:5000

### Test the Email Scraper

```
python email_scraper/fetch_email.py
```

### Load an Excel File Manually

Put a .xlsx file named sample.xlsx in the downloads/ folder then run:

```
python data_loader/load_excel.py
```

### Start the Automatic Scheduler

Run this in a separate PowerShell window and keep it open:

```
python scheduler/cron_job.py
```

The pipeline runs automatically every 4 hours.
To change the interval, edit CHECK_INTERVAL_HOURS in config/settings.py.

---

## Open Port 5000 on the Azure VM

The dashboard needs port 5000 to be open in the Azure firewall.

1. Go to portal.azure.com
2. Open your Virtual Machine
3. Click Networking in the left menu
4. Click Add inbound port rule
5. Set Destination port ranges to 5000
6. Set Protocol to TCP
7. Set Action to Allow
8. Click Save

---

## Troubleshooting

Problem: pyodbc connection error
Solution: Check DB credentials in settings.py. Make sure ODBC Driver 18 is installed.

Problem: Email login failed
Solution: Check EMAIL_PASS in settings.py. Make sure IMAP is enabled on the mailbox in Office 365 admin.

Problem: No files downloaded from email
Solution: The scraper only picks up UNREAD emails. If emails are already marked as read, they will be skipped.

Problem: Dashboard not loading from another computer
Solution: Make sure port 5000 is open in the Azure VM firewall (see instructions above).

Problem: Rows not inserting / wrong data
Solution: Update column_map in data_loader/load_excel.py to match the exact column headers in the Excel file.
