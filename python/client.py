"""Command-line booking client. Examples are in README.md."""
import argparse
from datetime import date
from db import connect, call, print_results

def main():
    parser=argparse.ArgumentParser(description="Little Lemon booking client")
    sub=parser.add_subparsers(dest="action",required=True)
    for a in ("max","list","report"):sub.add_parser(a)
    p=sub.add_parser("check");p.add_argument("date",type=date.fromisoformat);p.add_argument("table",type=int)
    for a in ("manage","add"):
        p=sub.add_parser(a);p.add_argument("id",type=int);p.add_argument("customer");p.add_argument("date",type=date.fromisoformat);p.add_argument("table",type=int)
    p=sub.add_parser("update");p.add_argument("id",type=int);p.add_argument("date",type=date.fromisoformat)
    p=sub.add_parser("cancel");p.add_argument("id",type=int)
    p=sub.add_parser("order-detail");p.add_argument("customer")
    a=parser.parse_args()
    con=connect(autocommit=True)
    try:
        print("Connected to Little Lemon.")
        if a.action in ("list","report"):
            cur=con.cursor(buffered=True)
            try:
                query=("SELECT BookingID,CustomerID,BookingDate,TableNumber FROM Bookings ORDER BY BookingDate,TableNumber"
                       if a.action=="list" else
                       "SELECT CuisineName,COUNT(DISTINCT OrderID) AS Orders,SUM(Sales) AS SourceSales FROM TableauSales GROUP BY CuisineName ORDER BY SourceSales DESC")
                cur.execute(query)
                print_results([(cur.column_names,cur.fetchall())])
            finally:cur.close()
        else:
            mapping={"max":("GetMaxQuantity",()),"check":("CheckBooking",()),
                     "manage":("ManageBooking",()),"add":("AddBooking",()),
                     "update":("UpdateBooking",()),"cancel":("CancelBooking",()),
                     "order-detail":("GetOrderDetail",())}
            routine,_=mapping[a.action]
            args=tuple(getattr(a,k) for k in {
                "max":(),"check":("date","table"),"manage":("id","customer","date","table"),
                "add":("id","customer","date","table"),"update":("id","date"),
                "cancel":("id",),"order-detail":("customer",)}[a.action])
            print_results(call(con,routine,args))
    finally:
        con.close()
        print("Connection closed.")

if __name__=="__main__":main()
