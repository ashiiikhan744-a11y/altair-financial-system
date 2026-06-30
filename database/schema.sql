-- =============================================================
-- schema.sql
-- Run this script ONCE in Azure SQL to create the data table.
--
-- How to run:
--   1. Open Azure Portal (portal.azure.com)
--   2. Go to your SQL Database
--   3. Click "Query Editor" in the left menu
--   4. Paste this entire script and click Run
-- =============================================================

CREATE TABLE financial_records (

    -- Auto-incrementing unique ID assigned to every row
    id            INT IDENTITY(1,1) PRIMARY KEY,

    -- Data columns loaded from the Excel file
    -- Update these names to match Dave's actual Excel column headers
    record_date   DATE,
    description   NVARCHAR(255),
    amount        DECIMAL(18, 2),
    category      NVARCHAR(100),
    status        NVARCHAR(50),

    -- Timestamp set automatically when each row is inserted
    loaded_at     DATETIME DEFAULT GETDATE()
);

-- Confirm that the table was created successfully
SELECT 'Table financial_records created successfully.' AS result;
