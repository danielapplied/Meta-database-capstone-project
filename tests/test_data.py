"""Offline reconciliation of the normalized CSVs, source grain and procedure definitions."""
import csv,json,re,unittest
from pathlib import Path
from decimal import Decimal
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def rows(name):
    with (ROOT/'data'/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))

class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.customers=rows('customers.csv');cls.menu=rows('menu.csv');cls.orders=rows('orders.csv')
        cls.details=rows('order_details.csv');cls.report=rows('tableau_sales.csv')
    def test_counts(self):
        self.assertEqual((len(self.customers),len(self.menu),len(self.orders),len(self.details),len(self.report)),(1000,72,1000,21000,21000))
    def test_keys(self):
        self.assertEqual(len({r['CustomerID'] for r in self.customers}),1000)
        self.assertEqual(len({r['MenuID'] for r in self.menu}),72)
        self.assertEqual(len({r['OrderID'] for r in self.orders}),1000)
        self.assertEqual(len({r['SourceRowNumber'] for r in self.details}),21000)
    def test_foreign_keys(self):
        ids={r['CustomerID'] for r in self.customers};m={r['MenuID'] for r in self.menu};o={r['OrderID'] for r in self.orders}
        self.assertTrue(all(r['CustomerID'] in ids and r['MenuID'] in m for r in self.orders))
        self.assertTrue(all(r['OrderID'] in o for r in self.details))
    def test_grain(self):
        self.assertEqual(set(Counter(r['OrderID'] for r in self.details).values()),{21})
        self.assertEqual(sum(int(r['Quantity']) for r in self.orders),2125)
        self.assertEqual(max(int(r['Quantity']) for r in self.orders),3)
    def test_financial_reconciliation(self):
        for field,expected in [('Sales','4631847.030'),('Cost','3087898.020')]:
            self.assertEqual(sum(Decimal(r[field]) for r in self.details),Decimal(expected))
            self.assertEqual(sum(Decimal(r[field]) for r in self.report),Decimal(expected))
        self.assertEqual(sum(Decimal(r['GrossMarginProxy']) for r in self.report),Decimal('1543949.010'))
    def test_joined_rows(self):
        d={r['SourceRowNumber']:r for r in self.details}
        o={r['OrderID']:r for r in self.orders}
        self.assertTrue(all(r['Sales']==d[r['SourceRowNumber']]['Sales'] and r['Cost']==d[r['SourceRowNumber']]['Cost'] and r['Quantity']==o[r['OrderID']]['Quantity'] for r in self.report))
    def test_sql_definitions(self):
        sql=(ROOT/'sql'/'02_procedures.sql').read_text()
        for name in ['GetMaxQuantity','ManageBooking','AddBooking','UpdateBooking','CancelBooking']:
            self.assertRegex(sql,rf'CREATE PROCEDURE {name}\b')
        self.assertRegex((ROOT/'sql'/'01_schema.sql').read_text(),r'UNIQUE \(BookingDate, TableNumber\)')
        self.assertIn('MAX(Quantity)',sql)
if __name__=='__main__':unittest.main(verbosity=2)
