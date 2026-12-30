-- MySQL 8.0.16+ / 8.4. Separate schema protects the earlier Little Lemon labs.
CREATE DATABASE IF NOT EXISTS little_lemon_capstone
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE little_lemon_capstone;

CREATE TABLE IF NOT EXISTS Customers (
  CustomerID VARCHAR(20) PRIMARY KEY,
  CustomerName VARCHAR(100) NOT NULL,
  City VARCHAR(100) NOT NULL,
  Country VARCHAR(100) NOT NULL,
  CountryCode CHAR(2) NOT NULL,
  INDEX ix_customer_name (CustomerName)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Menu (
  MenuID INT PRIMARY KEY,
  CuisineName VARCHAR(50) NOT NULL,
  CourseName VARCHAR(100) NOT NULL,
  StarterName VARCHAR(100) NOT NULL,
  DessertName VARCHAR(100) NOT NULL,
  Drink VARCHAR(100) NOT NULL,
  Sides VARCHAR(100) NOT NULL,
  UNIQUE KEY uq_menu (CuisineName, CourseName, StarterName, DessertName, Drink, Sides)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Employees (
  EmployeeID INT PRIMARY KEY,
  EmployeeName VARCHAR(100) NOT NULL,
  Role VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Bookings (
  BookingID INT PRIMARY KEY AUTO_INCREMENT,
  CustomerID VARCHAR(20) NOT NULL,
  BookingDate DATE NOT NULL,
  TableNumber INT NOT NULL,
  EmployeeID INT NULL,
  CONSTRAINT chk_booking_table CHECK (TableNumber > 0),
  CONSTRAINT uq_booking_slot UNIQUE (BookingDate, TableNumber),
  CONSTRAINT fk_booking_customer FOREIGN KEY (CustomerID) REFERENCES Customers(CustomerID),
  CONSTRAINT fk_booking_employee FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID),
  INDEX ix_booking_customer (CustomerID)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Orders (
  OrderID VARCHAR(20) PRIMARY KEY,
  CustomerID VARCHAR(20) NOT NULL,
  MenuID INT NOT NULL,
  BookingID INT NULL,
  OrderDate DATE NOT NULL,
  DeliveryDate DATE NOT NULL,
  Quantity INT NOT NULL,
  DeliveryCost DECIMAL(18,2) NOT NULL,
  CONSTRAINT chk_order_quantity CHECK (Quantity > 0),
  CONSTRAINT fk_order_customer FOREIGN KEY (CustomerID) REFERENCES Customers(CustomerID),
  CONSTRAINT fk_order_menu FOREIGN KEY (MenuID) REFERENCES Menu(MenuID),
  CONSTRAINT fk_order_booking FOREIGN KEY (BookingID) REFERENCES Bookings(BookingID) ON DELETE SET NULL,
  INDEX ix_order_date (OrderDate)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS OrderDetails (
  SourceRowNumber INT PRIMARY KEY,
  OrderID VARCHAR(20) NOT NULL,
  PostalCodeOriginal VARCHAR(100) NOT NULL,
  Cost DECIMAL(18,3) NOT NULL,
  Sales DECIMAL(18,3) NOT NULL,
  Discount DECIMAL(18,2) NOT NULL,
  CONSTRAINT chk_detail_amounts CHECK (Cost >= 0 AND Sales >= 0),
  CONSTRAINT fk_detail_order FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
  INDEX ix_detail_order (OrderID)
) ENGINE=InnoDB;

-- A record-level reporting view reproduces the workbook grain.
CREATE OR REPLACE VIEW TableauSales AS
SELECT d.SourceRowNumber, o.OrderID, o.OrderDate, o.DeliveryDate,
       c.CustomerID, c.CustomerName, c.City, c.Country, c.CountryCode,
       d.PostalCodeOriginal, d.Cost, d.Sales, o.Quantity, d.Discount,
       o.DeliveryCost, m.CourseName, m.CuisineName, m.StarterName,
       m.DessertName, m.Drink, m.Sides, YEAR(o.OrderDate) AS OrderYear,
       d.Sales - d.Cost AS GrossMarginProxy
FROM OrderDetails d
JOIN Orders o ON d.OrderID = o.OrderID
JOIN Customers c ON o.CustomerID = c.CustomerID
JOIN Menu m ON o.MenuID = m.MenuID;

-- One record per order ID; total sales is the sum of all its source detail rows.
CREATE OR REPLACE VIEW OrdersView AS
SELECT o.OrderID, o.CustomerID, o.Quantity, SUM(d.Cost) AS TotalCost, SUM(d.Sales) AS TotalSales
FROM Orders o JOIN OrderDetails d ON o.OrderID=d.OrderID
WHERE o.Quantity > 2
GROUP BY o.OrderID, o.CustomerID, o.Quantity;
