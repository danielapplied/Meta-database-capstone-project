USE little_lemon_capstone;
SHOW TABLES;
SELECT 'Customers' AS Entity,COUNT(*) AS Records FROM Customers
UNION ALL SELECT 'Menu',COUNT(*) FROM Menu
UNION ALL SELECT 'Orders',COUNT(*) FROM Orders
UNION ALL SELECT 'OrderDetails',COUNT(*) FROM OrderDetails
UNION ALL SELECT 'Bookings',COUNT(*) FROM Bookings;
SELECT COUNT(*) AS SourceRows, COUNT(DISTINCT OrderID) AS DistinctOrders,
       SUM(Sales) AS SourceSales, SUM(Cost) AS SourceCost
FROM TableauSales;
CALL GetMaxQuantity();
SHOW PROCEDURE STATUS WHERE Db='little_lemon_capstone';
SELECT * FROM OrdersView LIMIT 10;
SELECT CuisineName,SUM(Sales) AS SourceSales
FROM TableauSales GROUP BY CuisineName ORDER BY SourceSales DESC;
