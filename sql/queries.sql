USE PharmacyDB;

-- =========================================
-- CATEGORY
-- =========================================

-- all categories
SELECT * FROM Category;

-- category names in alphabetical order
SELECT Category_Name FROM Category
ORDER BY Category_Name;

-- categories whose description mentions "relieve"
SELECT * FROM Category
WHERE Description LIKE '%relieve%';

-- categories with ID 1, 2 or 3
SELECT * FROM Category
WHERE Category_ID IN (1, 2, 3);

-- renaming the columns using aliases
SELECT Category_ID AS ID, Category_Name AS Name
FROM Category;

-- aggregate: number of categories
SELECT COUNT(*) AS Total_Categories FROM Category;

-- aggregate: number of medicines in each category
SELECT C.Category_Name, COUNT(M.Medicine_ID) AS Num_Medicines
FROM Category C
LEFT JOIN Medicine M ON C.Category_ID = M.Category_ID
GROUP BY C.Category_Name;

-- =========================================
-- SUPPLIER
-- =========================================

-- all suppliers
SELECT * FROM Supplier;

-- suppliers located in Madinah
SELECT * FROM Supplier
WHERE Address LIKE '%Madinah%';

-- suppliers sorted by name (Z to A)
SELECT Supplier_Name, Phone FROM Supplier
ORDER BY Supplier_Name DESC;

-- suppliers with ID between 2 and 4
SELECT * FROM Supplier
WHERE Supplier_ID BETWEEN 2 AND 4;

-- suppliers that are not in Riyadh
SELECT Supplier_Name, Address FROM Supplier
WHERE NOT Address LIKE '%Riyadh%';

-- aggregate: number of suppliers
SELECT COUNT(*) AS Total_Suppliers FROM Supplier;

-- aggregate: number of purchases from each supplier
SELECT S.Supplier_Name, COUNT(P.Purchase_ID) AS Num_Purchases
FROM Supplier S
LEFT JOIN Purchase P ON S.Supplier_ID = P.Supplier_ID
GROUP BY S.Supplier_Name;

-- =========================================
-- EMPLOYEE
-- =========================================

-- all employees
SELECT * FROM Employee;

-- pharmacists only
SELECT * FROM Employee
WHERE Role = 'Pharmacist';

-- the different roles in the pharmacy (no duplicates)
SELECT DISTINCT Role FROM Employee;

-- cashiers or inventory managers
SELECT Employee_Name, Role FROM Employee
WHERE Role = 'Cashier' OR Role = 'Inventory Manager';

-- INTERSECT: employees who recorded both purchases and sales
SELECT Employee_ID FROM Purchase
INTERSECT
SELECT Employee_ID FROM Sale;

-- aggregate: number of employees
SELECT COUNT(*) AS Total_Employees FROM Employee;

-- aggregate: number of employees in each role
SELECT Role, COUNT(*) AS Num_Employees
FROM Employee
GROUP BY Role;

-- =========================================
-- MEDICINE
-- =========================================

-- all medicines
SELECT * FROM Medicine;

-- medicines priced between 15 and 25 SAR, cheapest first
SELECT Medicine_Name, Sale_Price FROM Medicine
WHERE Sale_Price BETWEEN 15 AND 25
ORDER BY Sale_Price;

-- medicines whose name starts with "Vitamin"
SELECT * FROM Medicine
WHERE Medicine_Name LIKE 'Vitamin%';

-- arithmetic: price after adding 15% VAT
SELECT Medicine_Name, Sale_Price, Sale_Price * 1.15 AS Price_With_VAT
FROM Medicine;

-- UNION: medicines that are painkillers or cost more than 25 SAR
SELECT Medicine_Name FROM Medicine WHERE Category_ID = 1
UNION
SELECT Medicine_Name FROM Medicine WHERE Sale_Price > 25;

-- aggregate: average medicine price
SELECT AVG(Sale_Price) AS Average_Price FROM Medicine;

-- aggregate: highest and lowest medicine price
SELECT MAX(Sale_Price) AS Highest_Price, MIN(Sale_Price) AS Lowest_Price
FROM Medicine;

-- =========================================
-- PURCHASE
-- =========================================

-- all purchases
SELECT * FROM Purchase;

-- purchases made in the first 10 days of October
SELECT * FROM Purchase
WHERE Purchase_Date BETWEEN '2026-10-01' AND '2026-10-10';

-- purchases from supplier 1 or 3
SELECT * FROM Purchase
WHERE Supplier_ID IN (1, 3);

-- purchases recorded by employee 4, newest first
SELECT * FROM Purchase
WHERE Employee_ID = 4
ORDER BY Purchase_Date DESC;

-- purchases not recorded by employee 4
SELECT * FROM Purchase
WHERE NOT Employee_ID = 4;

-- aggregate: number of purchases
SELECT COUNT(*) AS Total_Purchases FROM Purchase;

-- aggregate: date of the first and last purchase
SELECT MIN(Purchase_Date) AS First_Purchase, MAX(Purchase_Date) AS Last_Purchase
FROM Purchase;

-- =========================================
-- BATCH
-- =========================================

-- all batches
SELECT * FROM Batch;

-- batches that expire before June 2027, soonest first
SELECT Batch_Number, Expiration_Date FROM Batch
WHERE Expiration_Date < '2027-06-01'
ORDER BY Expiration_Date;

-- arithmetic: value of the stock in each batch
SELECT Batch_Number, Unit_Cost, Stock_Quantity, Unit_Cost * Stock_Quantity AS Stock_Value
FROM Batch;

-- batches of Amoxicillin (batch numbers starting with AMX)
SELECT * FROM Batch
WHERE Batch_Number LIKE 'AMX%';

-- batches with less than 50 units and a unit cost above 10 SAR
SELECT * FROM Batch
WHERE Stock_Quantity < 50 AND Unit_Cost > 10;

-- aggregate: total units in stock
SELECT SUM(Stock_Quantity) AS Total_Units FROM Batch;

-- aggregate: average unit cost
SELECT AVG(Unit_Cost) AS Average_Unit_Cost FROM Batch;

-- =========================================
-- SALE
-- =========================================

-- all sales
SELECT * FROM Sale;

-- sales made on 22 October
SELECT * FROM Sale
WHERE Sale_Date = '2026-10-22';

-- the different days that had sales
SELECT DISTINCT Sale_Date FROM Sale;

-- sales made by employees 3 and 5, by date
SELECT * FROM Sale
WHERE Employee_ID IN (3, 5)
ORDER BY Sale_Date;

-- EXCEPT: employees who made sales but never recorded a purchase
SELECT Employee_ID FROM Sale
EXCEPT
SELECT Employee_ID FROM Purchase;

-- aggregate: number of sales
SELECT COUNT(*) AS Total_Sales FROM Sale;

-- aggregate: number of different employees who made sales
SELECT COUNT(DISTINCT Employee_ID) AS Employees_Who_Sold FROM Sale;

-- =========================================
-- SALE ITEM
-- =========================================

-- all sale items
SELECT * FROM Sale_Item;

-- arithmetic: total of each line (quantity x price)
SELECT Sale_Item_ID, Quantity_Sold, Unit_Sale_Price, Quantity_Sold * Unit_Sale_Price AS Line_Total
FROM Sale_Item;

-- items sold in more than one unit, largest first
SELECT * FROM Sale_Item
WHERE Quantity_Sold > 1
ORDER BY Quantity_Sold DESC;

-- items sold at a price between 15 and 25 SAR
SELECT * FROM Sale_Item
WHERE Unit_Sale_Price BETWEEN 15 AND 25;

-- items from sale 1 or sale 2
SELECT * FROM Sale_Item
WHERE Sale_ID = 1 OR Sale_ID = 2;

-- aggregate: total revenue from all sales
SELECT SUM(Quantity_Sold * Unit_Sale_Price) AS Total_Revenue FROM Sale_Item;

-- aggregate: total units sold
SELECT SUM(Quantity_Sold) AS Total_Units_Sold FROM Sale_Item;

-- =========================================
-- INNER JOIN
-- =========================================

-- medicines with their category names
SELECT M.Medicine_Name, C.Category_Name, M.Sale_Price
FROM Medicine M
INNER JOIN Category C
ON M.Category_ID = C.Category_ID;

-- purchase report: each purchase with its supplier and employee names
SELECT P.Purchase_ID, P.Purchase_Date, S.Supplier_Name, E.Employee_Name
FROM Purchase P
INNER JOIN Supplier S
ON P.Supplier_ID = S.Supplier_ID
INNER JOIN Employee E
ON P.Employee_ID = E.Employee_ID;

-- =========================================
-- LEFT OUTER JOIN
-- =========================================

-- all employees and the purchases they recorded (cashiers show NULL)
SELECT E.Employee_Name, E.Role, P.Purchase_ID
FROM Employee E
LEFT JOIN Purchase P
ON E.Employee_ID = P.Employee_ID;

-- IS NULL: employees who never recorded a purchase
SELECT E.Employee_Name, E.Role
FROM Employee E
LEFT JOIN Purchase P
ON E.Employee_ID = P.Employee_ID
WHERE P.Purchase_ID IS NULL;

-- =========================================
-- RIGHT OUTER JOIN
-- =========================================

-- all batches and the items sold from them (an unsold batch shows NULL)
SELECT B.Batch_Number, SI.Sale_Item_ID, SI.Quantity_Sold
FROM Sale_Item SI
RIGHT JOIN Batch B
ON SI.Batch_ID = B.Batch_ID;

-- =========================================
-- GROUP BY + HAVING
-- =========================================

-- inventory: total stock of each medicine from its batches
SELECT M.Medicine_Name, SUM(B.Stock_Quantity) AS Total_Stock
FROM Medicine M
INNER JOIN Batch B
ON M.Medicine_ID = B.Medicine_ID
GROUP BY M.Medicine_Name;

-- low stock: medicines whose total stock is below their minimum level
SELECT M.Medicine_Name, M.Minimum_Stock_Level, SUM(B.Stock_Quantity) AS Total_Stock
FROM Medicine M
INNER JOIN Batch B
ON M.Medicine_ID = B.Medicine_ID
GROUP BY M.Medicine_Name, M.Minimum_Stock_Level
HAVING SUM(B.Stock_Quantity) < M.Minimum_Stock_Level;

-- revenue per medicine, only medicines that made more than 40 SAR
SELECT M.Medicine_Name, SUM(SI.Quantity_Sold * SI.Unit_Sale_Price) AS Revenue
FROM Sale_Item SI
INNER JOIN Batch B
ON SI.Batch_ID = B.Batch_ID
INNER JOIN Medicine M
ON B.Medicine_ID = M.Medicine_ID
GROUP BY M.Medicine_Name
HAVING SUM(SI.Quantity_Sold * SI.Unit_Sale_Price) > 40;

-- employees who made 3 or more sales
SELECT Employee_ID, COUNT(*) AS Num_Sales
FROM Sale
GROUP BY Employee_ID
HAVING COUNT(*) >= 3;

-- =========================================
-- VIEWS
-- =========================================

-- sales report: everything sold, by whom, and at what price
SELECT * FROM Sale_Details;

-- total stock of each medicine
SELECT * FROM Medicine_Stock;

-- low stock using the view
SELECT * FROM Medicine_Stock
WHERE Total_Stock < Minimum_Stock_Level;

-- =========================================
-- INSERT / UPDATE / DELETE
-- (kept at the end so they don't change the results above)
-- =========================================

-- INSERT: add a new supplier
INSERT INTO Supplier (Supplier_ID, Supplier_Name, Phone, Address)
VALUES (6, 'Al-Noor Pharma', '0581234567', 'Tabuk, Saudi Arabia');

-- UPDATE: raise the price of Panadol
UPDATE Medicine
SET Sale_Price = 13.00
WHERE Medicine_ID = 1;

-- TRIGGER test: a new sale of 5 Panadol from batch 1 (stock 100)
INSERT INTO Sale (Sale_ID, Sale_Date, Employee_ID)
VALUES (11, '2026-10-25', 3);

INSERT INTO Sale_Item (Sale_Item_ID, Sale_ID, Batch_ID, Quantity_Sold, Unit_Sale_Price)
VALUES (16, 11, 1, 5, 13.00);

-- the trigger reduced batch 1 from 100 to 95
SELECT Batch_ID, Batch_Number, Stock_Quantity FROM Batch
WHERE Batch_ID = 1;

-- DELETE: remove sale 11; its sale items are deleted too (ON DELETE CASCADE)
DELETE FROM Sale
WHERE Sale_ID = 11;

SELECT * FROM Sale_Item
WHERE Sale_ID = 11;
