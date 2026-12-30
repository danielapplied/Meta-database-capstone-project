"""Normalize the supplied training workbook without discarding its 21,000 source records."""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
HEADERS = ['Row Number','Order ID','Order Date','Delivery Date','Customer ID','Customer Name','City','Country','Postal Code','Cost','Sales','Quantity','Discount','Delivery Cost','Course Name','Cuisine Name','Starter Name','Desert Name','Drink','Sides']
# Country Code precedes Cost in the actual workbook; use named columns rather than positions.
def money(value, places=3):
    return Decimal(str(value)).quantize(Decimal(10) ** -places, rounding=ROUND_HALF_UP)

def store_unique(target, key, value):
    if key in target and target[key] != value:
        raise ValueError(f"Inconsistent header for {key!r}: {target[key]!r} vs {value!r}")
    target[key] = value

def write_csv(path, names, values):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(names)
        w.writerows(values)

def prepare(source, out):
    import openpyxl
    out.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(source, read_only=True, data_only=True)
    try:
        it = wb['Orders'].values
        names = [str(x).strip() for x in next(it)]
        data = [dict(zip(names, r)) for r in it if any(v is not None for v in r)]
    finally:
        wb.close()
    menus = sorted({tuple(r[k] for k in ('Cuisine Name','Course Name','Starter Name','Desert Name','Drink','Sides')) for r in data})
    menu_ids = {v:i for i,v in enumerate(menus,1)}
    customers, orders, details, report = {}, {}, {}, []
    for r in data:
        cid, oid = r['Customer ID'],r['Order ID']
        customer = (cid,r['Customer Name'],r['City'],r['Country'],r['Country Code'])
        store_unique(customers,cid,customer)
        combo = tuple(r[k] for k in ('Cuisine Name','Course Name','Starter Name','Desert Name','Drink','Sides'))
        order = (oid,cid,menu_ids[combo],r['Order Date'].date().isoformat(),r['Delivery Date'].date().isoformat(),int(r['Quantity']),money(r['Delivery Cost'],2))
        store_unique(orders,oid,order)
        row_num = int(r['Row Number'])
        if row_num in details: raise ValueError(f'Duplicate source row {row_num}')
        cost,sales,discount = money(r['Cost']),money(r['Sales']),money(r['Discount'],2)
        # Preserve source postal values as text, including invalid-looking numbers.
        details[row_num] = (row_num,oid,str(r['Postal Code']),cost,sales,discount)
        report.append((row_num,oid,order[3],order[4],cid,*customer[1:],str(r['Postal Code']),cost,sales,order[5],discount,order[6],combo[1],combo[0],*combo[2:],r['Order Date'].year,sales-cost))
    write_csv(out/'customers.csv',['CustomerID','CustomerName','City','Country','CountryCode'],customers.values())
    write_csv(out/'menu.csv',['MenuID','CuisineName','CourseName','StarterName','DessertName','Drink','Sides'],[(menu_ids[v],*v) for v in menus])
    write_csv(out/'orders.csv',['OrderID','CustomerID','MenuID','OrderDate','DeliveryDate','Quantity','DeliveryCost'],orders.values())
    write_csv(out/'order_details.csv',['SourceRowNumber','OrderID','PostalCodeOriginal','Cost','Sales','Discount'],details.values())
    fields=['SourceRowNumber','OrderID','OrderDate','DeliveryDate','CustomerID','CustomerName','City','Country','CountryCode','PostalCodeOriginal','Cost','Sales','Quantity','Discount','DeliveryCost','CourseName','CuisineName','StarterName','DessertName','Drink','Sides','OrderYear','GrossMarginProxy']
    write_csv(out/'tableau_sales.csv',fields,report)
    summary = {
      'source_rows':len(details),'customers':len(customers),'menus':len(menus),'distinct_orders':len(orders),
      'rows_per_order_distribution':dict(Counter(Counter(x[1] for x in details.values()).values())),
      'source_sales':str(sum(x[4] for x in details.values())),
      'source_cost':str(sum(x[3] for x in details.values())),
      'gross_margin_proxy':str(sum(x[4]-x[3] for x in details.values())),
      'max_order_quantity':max(x[5] for x in orders.values()),
      'order_header_quantity_sum':sum(x[5] for x in orders.values()),
      'source_row_quantity_sum':sum(x[12] for x in report),
      'delivery_before_order_distinct_orders':sum(x[4]<x[3] for x in orders.values()),
      'delivery_before_order_source_rows':sum(x[3]<x[2] for x in report)
    }
    (out/'reconciliation.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
    return summary

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('workbook',type=Path,nargs='?',default=ROOT/'data'/'Little-Lemon data.xlsx')
    args=p.parse_args()
    prepare(args.workbook,ROOT/'data')
