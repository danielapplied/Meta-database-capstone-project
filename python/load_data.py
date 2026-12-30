"""Load normalized CSV tables into MySQL. Runs atomically; reruns update source fields."""
import csv
import json
from pathlib import Path
from decimal import Decimal
from db import connect

ROOT=Path(__file__).resolve().parents[1]
TABLES=[
 ("Customers","customers.csv",["CustomerID","CustomerName","City","Country","CountryCode"]),
 ("Menu","menu.csv",["MenuID","CuisineName","CourseName","StarterName","DessertName","Drink","Sides"]),
 ("Orders","orders.csv",["OrderID","CustomerID","MenuID","OrderDate","DeliveryDate","Quantity","DeliveryCost"]),
 ("OrderDetails","order_details.csv",["SourceRowNumber","OrderID","PostalCodeOriginal","Cost","Sales","Discount"]),
]

def load(connection):
    cursor=connection.cursor(buffered=True)
    try:
        for table,filename,fields in TABLES:
            # All identifiers are fixed constants; user data goes through placeholders.
            update=", ".join(f"{c}=VALUES({c})" for c in fields[1:])
            sql=f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join(['%s']*len(fields))}) ON DUPLICATE KEY UPDATE {update}"
            with (ROOT/"data"/filename).open(encoding="utf-8",newline="") as f:
                reader=csv.DictReader(f)
                batch=[]
                for row in reader:
                    batch.append(tuple(row[c] for c in fields))
                    if len(batch)>=500:
                        cursor.executemany(sql,batch);batch.clear()
                if batch: cursor.executemany(sql,batch)
            print(f"Loaded {table}.")
        # The provided workbook has no booking or employee records; only seed explicitly labeled demos.
        cursor.execute("INSERT INTO Employees(EmployeeID,EmployeeName,Role) VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE EmployeeID=EmployeeID",
                       (1,"Demo staff member","Restaurant manager"))
        expected=json.loads((ROOT/"data"/"reconciliation.json").read_text())
        cursor.execute("SELECT COUNT(*),COUNT(DISTINCT OrderID),SUM(Sales),SUM(Cost) FROM TableauSales")
        actual=cursor.fetchone()
        wanted=(expected["source_rows"],expected["distinct_orders"],Decimal(expected["source_sales"]),Decimal(expected["source_cost"]))
        if actual!=wanted:
            raise RuntimeError(f"Reconciliation failed: {actual!r} != {wanted!r}. Use a dedicated empty project schema.")
        connection.commit()
        print("Committed the workbook import. Source rows, order count, sales and cost reconciled:",actual)
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()

if __name__=="__main__":
    connection=connect()
    try: load(connection)
    finally: connection.close()
