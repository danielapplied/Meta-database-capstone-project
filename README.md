# Little Lemon database capstone

A MySQL 8 relational booking system and Python client using the supplied course workbook. The analysis preserves its 21,000 source rows, which represent 1,000 distinct order IDs (21 varying records per ID). This is a separate project schema, **little_lemon_capstone**, to avoid damaging the previous little_lemon_db assessment.

## Quick start (Windows, native local MySQL)

1. Open MySQL Workbench and connect to your local MySQL 8 instance.
2. File > Open SQL Script > select `sql/01_schema.sql`. Execute all statements (lightning bolt). Execute `sql/02_procedures.sql` the same way. Refresh Schemas. Confirm the schema and routines exist.
3. Open PowerShell or the VS Code terminal in this project directory:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   $env:MYSQL_HOST = "127.0.0.1"
   $env:MYSQL_PORT = "3306"
   $env:MYSQL_USER = "root"
   .\.venv\Scripts\python.exe python/load_data.py
   .\.venv\Scripts\python.exe tests/test_data.py
   .\.venv\Scripts\python.exe tests/live_test.py
   .\.venv\Scripts\python.exe python/client.py max
   .\.venv\Scripts\python.exe python/client.py list
   .\.venv\Scripts\python.exe -m jupyterlab
   ```
4. Double-click Little_Lemon_Python_Client.ipynb in JupyterLab. Kernel > Restart Kernel and Run All Cells. Enter the actual local MySQL password when prompted. Save after checking results. Delete passwords from notebook output if any appear (the provided client uses getpass).
5. Run sql/03_verify.sql in Workbench, and optionally sql/04_booking_demo.sql on a fresh project database (it commits, then cancels demo bookings). Do not run the demo on production.

If MySQL is on port 3307, change MYSQL_PORT accordingly. If using Linux, use `python3 -m venv .venv` and `.venv/bin/python`, and use `export MYSQL_PORT=3306 MYSQL_USER=root` instead of PowerShell environment variables.

## Optional MySQL Docker workflow

This starts a dedicated local MySQL 8.4 instance on port 3307. Set the password privately in the current shell (do not put it in Git); in PowerShell 7, `$env:MYSQL_ROOT_PASSWORD = Read-Host -MaskInput "Local Docker MySQL password"`, or on Linux `read -rsp "Local Docker MySQL password: " MYSQL_ROOT_PASSWORD; export MYSQL_ROOT_PASSWORD; echo`. Similarly set LEMON_APP_PASSWORD to a different local password (PowerShell 7: `$env:LEMON_APP_PASSWORD = Read-Host -MaskInput "Application password"`; Linux: `read -rsp "Application password: " LEMON_APP_PASSWORD; export LEMON_APP_PASSWORD; echo`). Then:
```
docker compose up -d
docker compose ps
```
MySQL initialization scripts execute on the first start of an empty data volume. Wait until healthy. Connect locally in Workbench at 127.0.0.1 port 3307, user lemon_app, the application password. Set MYSQL_PORT to 3307 and MYSQL_USER to lemon_app for Python. If an existing volume was used, execute both SQL scripts manually in Workbench. Do not delete a volume containing valuable data.

## Booking client
The workbook has no booking records. Use the first ID in data/customers.csv for a synthetic booking; use an unused booking ID and future date. Example in PowerShell (replace CUSTOMER_ID with one in the CSV):
```powershell
.\.venv\Scripts\python.exe python/client.py check 2099-07-01 3
.\.venv\Scripts\python.exe python/client.py manage 990100 CUSTOMER_ID 2099-07-01 3
.\.venv\Scripts\python.exe python/client.py add 990101 CUSTOMER_ID 2099-07-02 3
.\.venv\Scripts\python.exe python/client.py update 990101 2099-07-03
.\.venv\Scripts\python.exe python/client.py list
.\.venv\Scripts\python.exe python/client.py cancel 990100
.\.venv\Scripts\python.exe python/client.py cancel 990101
.\.venv\Scripts\python.exe python/client.py report
```
AddBooking delegates to ManageBooking, which uses a transaction and UNIQUE(BookingDate,TableNumber) to reject simultaneous bookings. Date-level reservations deliberately match the course's booking scenario; no time slots were provided. UpdateBooking changes the date and refuses conflicting dates. CancelBooking removes the booking; any linked orders remain with a NULL booking reference. The routines commit their own transactions: call them as standalone operations.

## Original data and grain
- Original workbook: data/Little-Lemon data.xlsx.
- Normalized CSVs: customers.csv, menu.csv, orders.csv, order_details.csv; prebuilt from the workbook and reconciled. To regenerate: `python python/prepare_data.py`.
- TableauSales view and data/tableau_sales.csv have identical field names, one row per original record. Order header quantity and delivery cost are repeated across detail rows; do **not** use SUM of these columns as distinct-order quantities/costs. Use Orders for unique-order metrics.
- 446 distinct orders (9,366 detail rows) have delivery date before order date; preserved and flagged, not silently corrected. Postal codes are preserved as source text, even unusual numeric values. Sales are recorded at 3 decimals; currency was not specified. GrossMarginProxy = Sales - Cost, not verified net profit.
- No booking data was in the source workbook. One staff entry is explicitly a demonstration record and the test creates synthetic bookings. No original employee facts are assumed.

## Tableau and Workbench deliverables
- diagrams/Little_Lemon_ERD.png is the actual logical relationship diagram (generated from schema design, not a Workbench screenshot).
- tableau/Little_Lemon_Sales_Starter.twbx is a packaged XML starter containing five worksheets, one dashboard, and local data. It has not been opened in Tableau Desktop. Follow tableau/Tableau_Instructions.md to verify or rebuild, then save a native packaged workbook.
- tableau/Little_Lemon_Analysis_Preview.png and individual chart PNGs are actual offline source-data analysis, not screenshots of Tableau.
- Use Workbench Database > Reverse Engineer, select only little_lemon_capstone and finish, then File > Save Model As to produce Little_Lemon.mwb. Use the diagram to arrange tables. Do not select or alter earlier project schemas.
- The PDF guide and docs/Submission_Checklist.md list evidence filenames and GitHub steps.

## Verification status
Offline tests were run successfully: the 21,000 source rows, financial sums, uniqueness, foreign keys, quantities, and required SQL definitions reconcile. No MySQL server, MySQL Workbench, or Tableau Desktop was available here, so live procedure execution, native Workbench model creation, Tableau rendering and GitHub publication must be verified by you on your machine. The Python notebook is deliberately unexecuted. Do not label offline PNGs as native screenshots.

## Privacy / GitHub
The dataset includes customer names and location values. Keep the repository private until you have verified that the supplied training data may be shared with peers, and remove any local credentials/exports containing secrets. Do not publish your MySQL root password. Confirm course requirements and share only the files authorized for peer review.
