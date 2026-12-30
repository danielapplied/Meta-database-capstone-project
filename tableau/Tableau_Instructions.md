# Tableau Desktop verification and rebuild

## A. Open the editable starter
1. Open Little_Lemon_Sales_Starter.twbx in Tableau Desktop. This is a generated XML starter, not a workbook previously saved in Tableau. Desktop must validate it.
2. If asked to locate a text data source, browse to Tableau's project subfolder Data/tableau_sales.csv or Data/top_customer_sales.csv as appropriate. Verify field types: OrderDate/DeliveryDate = Date, OrderYear = Number (whole, discrete), Sales/Cost/GrossMarginProxy = Number (decimal), CustomerName/CuisineName/CourseName = String.
3. Inspect all five worksheet tabs and dashboard. Sort categorical bar charts descending; show marks labels; format Sales and GrossMarginProxy as numbers with two decimals. Do not assume a currency.
4. If the workbook fails to load or renders incorrectly, build a native workbook from the following field-placement instructions. Use Tableau Desktop File > Save As > Tableau Packaged Workbook (*.twbx) to produce Little_Lemon_Sales.twbx.
   
## B. Connect to MySQL (assignment requirement)
1. Start MySQL and load the project.
2. In Tableau Desktop, select Connect > To a Server > MySQL. Install the official MySQL driver if prompted. For native local MySQL, use Server 127.0.0.1 and Port 3306 (Docker: 3307). Sign in using your authorized local credentials (Docker: lemon_app and its application password).
3. Choose little_lemon_capstone and drag the TableauSales view to the data area. Confirm the row count and field types; this is the same grain as the supplied CSV.
4. If Desktop cannot connect, use Connect > Text File > Data/tableau_sales.csv to build while resolving your MySQL connection. For a peer-review portable workbook, create a local extract from the MySQL source, or use the CSV copy. Do not embed database passwords.
5. For the top customer worksheet on MySQL, use CustomerName on Rows and SUM(Sales) on Columns. Filter CustomerName > Top > By field > Top 10 by SUM(Sales).

## C. Native worksheets
| Sheet | Rows | Columns | Marks / options |
|---|---|---|---|
| Customer Sales | CustomerName | SUM(Sales) | Bar; top 10 by SUM(Sales); sort descending |
| Cuisine Sales | CuisineName | SUM(Sales) | Bar; descending |
| Sales Trend | SUM(Sales) | OrderYear (discrete, ascending) | Line; partial years 2019 and 2023 |
| Profit Proxy by Cuisine | CuisineName | SUM(GrossMarginProxy) | Bar; descending |
| Course Sales | CourseName | SUM(Sales) | Bar; descending |

Add a new dashboard named Little Lemon Sales Dashboard. Set size 1200 x 850. Drag Customer Sales and Cuisine Sales to the upper row, Sales Trend and Profit Proxy by Cuisine to the lower row. Add Course Sales as its own worksheet. If using one MySQL data source, add a CuisineName filter and apply to compatible worksheets; Top 10 should recalculate when the context filter is used. When using the separate static top-customer CSV, don't claim the dashboard cuisine filter updates that sheet.

Check total SUM(Sales) = 4,631,847.030, COUNTD(OrderID) = 1,000; SUM(Cost) = 3,087,898.020, SUM(GrossMarginProxy) = 1,543,949.010. Italian sales = 2,315,556.210. Rendered PNG preview demonstrates reference values without pretending to be Tableau.

## D. Evidence
Capture the actual Tableau data source connection, five worksheets, and dashboard. Save the native packaged workbook after validation. Use the screenshots names in the evidence README.

Official reference: https://help.tableau.com/current/pro/desktop/en-us/save_savework_packagedworkbooks.htm
