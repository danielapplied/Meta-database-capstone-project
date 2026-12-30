-- Run once on a fresh project DB. Uses a reserved demo ID range and future dates.
-- Review before executing on an existing DB. Procedures commit their own transactions.
USE little_lemon_capstone;
SET @customer = (SELECT CustomerID FROM Customers ORDER BY CustomerID LIMIT 1);
CALL CheckBooking('2099-06-01',98);
CALL ManageBooking(990001,@customer,'2099-06-01',98);
CALL AddBooking(990002,@customer,'2099-06-01',98); -- rejected duplicate slot
CALL AddBooking(990002,@customer,'2099-06-02',98);
CALL UpdateBooking(990002,'2099-06-01'); -- conflict, original date stays intact
CALL UpdateBooking(990002,'2099-06-03');
SELECT * FROM Bookings WHERE BookingID IN (990001,990002);
CALL CancelBooking(990001);
CALL CancelBooking(990002);
SELECT * FROM Bookings WHERE BookingID IN (990001,990002); -- no rows
