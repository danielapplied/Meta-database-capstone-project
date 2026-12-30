"""Local integration test against the dedicated imported MySQL database; never run on production."""
import sys
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from db import connect,call,print_results

def run():
    c=connect(autocommit=True)
    cur=c.cursor(buffered=True)
    ids=(990011,990012)
    created=set()
    try:
        cur.execute("SELECT CustomerID FROM Customers ORDER BY CustomerID LIMIT 1")
        customer=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM Bookings WHERE BookingID IN (%s,%s) OR (BookingDate IN (%s,%s,%s) AND TableNumber=%s)",
                    (*ids,"2099-06-11","2099-06-12","2099-06-13",97))
        assert cur.fetchone()[0]==0,"Demo ID or slot already used; stop instead of overwriting"
        def invoke(name,args=()):
            result=call(c,name,args)
            print(name,args);print_results(result)
            return result[0][1][0][0]
        assert invoke("GetMaxQuantity")==3
        assert "available" in invoke("CheckBooking",(date(2099,6,11),97))
        assert "successfully" in invoke("ManageBooking",(ids[0],customer,date(2099,6,11),97))
        created.add(ids[0])
        assert "rejected" in invoke("AddBooking",(ids[1],customer,date(2099,6,11),97))
        assert "already booked" in invoke("CheckBooking",(date(2099,6,11),97))
        assert "successfully" in invoke("AddBooking",(ids[1],customer,date(2099,6,12),97))
        created.add(ids[1])
        assert "rejected" in invoke("UpdateBooking",(ids[1],date(2099,6,11)))
        cur.execute("SELECT BookingDate FROM Bookings WHERE BookingID=%s",(ids[1],))
        assert cur.fetchone()[0]==date(2099,6,12)
        assert "successfully" in invoke("UpdateBooking",(ids[1],date(2099,6,13)))
        cur.execute("SELECT BookingDate FROM Bookings WHERE BookingID=%s",(ids[1],))
        assert cur.fetchone()[0]==date(2099,6,13)
        for i in ids:
            assert "successfully" in invoke("CancelBooking",(i,))
            created.discard(i)
        cur.execute("SELECT COUNT(*) FROM Bookings WHERE BookingID IN (%s,%s)",ids)
        assert cur.fetchone()[0]==0
        print("All live booking procedure checks passed.")
    finally:
        try:
            for i in created: call(c,"CancelBooking",(i,))
        finally:
            cur.close();c.close()
if __name__=="__main__":run()
