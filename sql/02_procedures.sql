USE little_lemon_capstone;
DELIMITER //

DROP PROCEDURE IF EXISTS GetMaxQuantity//
CREATE PROCEDURE GetMaxQuantity()
READS SQL DATA SQL SECURITY INVOKER
BEGIN
  SELECT MAX(Quantity) AS MaxQuantity FROM Orders;
END//

DROP PROCEDURE IF EXISTS CheckBooking//
CREATE PROCEDURE CheckBooking(IN p_date DATE, IN p_table INT)
READS SQL DATA SQL SECURITY INVOKER
BEGIN
  SELECT CASE WHEN EXISTS (
    SELECT 1 FROM Bookings WHERE BookingDate=p_date AND TableNumber=p_table
  ) THEN CONCAT('Table ',p_table,' is already booked')
    ELSE CONCAT('Table ',p_table,' is available') END AS BookingStatus;
END//

-- ManageBooking is the transaction-safe creation operation.
-- The unique date/table key protects against two simultaneous attempts.
DROP PROCEDURE IF EXISTS ManageBooking//
CREATE PROCEDURE ManageBooking(
    IN p_booking_id INT, IN p_customer_id VARCHAR(20),
    IN p_date DATE, IN p_table INT)
MODIFIES SQL DATA SQL SECURITY INVOKER
BEGIN
  DECLARE EXIT HANDLER FOR 1062
  BEGIN
    ROLLBACK;
    SELECT 'Booking rejected: booking ID or date/table is already reserved' AS Confirmation;
  END;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;
  IF p_booking_id IS NULL OR p_booking_id <= 0 OR p_customer_id IS NULL
     OR p_date IS NULL OR p_table IS NULL OR p_table <= 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Valid booking ID, customer, date and table are required';
  END IF;
  START TRANSACTION;
  INSERT INTO Bookings(BookingID,CustomerID,BookingDate,TableNumber)
  VALUES(p_booking_id,p_customer_id,p_date,p_table);
  COMMIT;
  SELECT CONCAT('Booking ',p_booking_id,' added successfully') AS Confirmation;
END//

DROP PROCEDURE IF EXISTS AddBooking//
CREATE PROCEDURE AddBooking(
    IN p_booking_id INT, IN p_customer_id VARCHAR(20),
    IN p_date DATE, IN p_table INT)
MODIFIES SQL DATA SQL SECURITY INVOKER
BEGIN
  CALL ManageBooking(p_booking_id,p_customer_id,p_date,p_table);
END//

DROP PROCEDURE IF EXISTS UpdateBooking//
CREATE PROCEDURE UpdateBooking(IN p_booking_id INT, IN p_date DATE)
MODIFIES SQL DATA SQL SECURITY INVOKER
BEGIN
  DECLARE v_id INT DEFAULT NULL;
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_id=NULL;
  DECLARE EXIT HANDLER FOR 1062
  BEGIN
    ROLLBACK;
    SELECT 'Booking update rejected: new date/table is already reserved' AS Confirmation;
  END;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;
  IF p_booking_id IS NULL OR p_date IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Booking ID and date are required';
  END IF;
  START TRANSACTION;
  SELECT BookingID INTO v_id FROM Bookings WHERE BookingID=p_booking_id FOR UPDATE;
  IF v_id IS NULL THEN
    ROLLBACK;
    SELECT CONCAT('Booking ',p_booking_id,' does not exist') AS Confirmation;
  ELSE
    UPDATE Bookings SET BookingDate=p_date WHERE BookingID=p_booking_id;
    COMMIT;
    SELECT CONCAT('Booking ',p_booking_id,' updated successfully') AS Confirmation;
  END IF;
END//

DROP PROCEDURE IF EXISTS CancelBooking//
CREATE PROCEDURE CancelBooking(IN p_booking_id INT)
MODIFIES SQL DATA SQL SECURITY INVOKER
BEGIN
  DECLARE v_affected INT;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;
  START TRANSACTION;
  DELETE FROM Bookings WHERE BookingID=p_booking_id;
  SET v_affected=ROW_COUNT();
  COMMIT;
  SELECT IF(v_affected=1,
    CONCAT('Booking ',p_booking_id,' cancelled successfully'),
    CONCAT('Booking ',p_booking_id,' does not exist')) AS Confirmation;
END//

DROP PROCEDURE IF EXISTS GetOrderDetail//
CREATE PROCEDURE GetOrderDetail(IN p_customer_id VARCHAR(20))
READS SQL DATA SQL SECURITY INVOKER
BEGIN
  SELECT o.OrderID,o.Quantity,SUM(d.Sales) AS TotalSales
  FROM Orders o JOIN OrderDetails d ON o.OrderID=d.OrderID
  WHERE o.CustomerID=p_customer_id
  GROUP BY o.OrderID,o.Quantity;
END//

DELIMITER ;
