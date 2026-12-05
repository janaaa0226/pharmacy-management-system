DROP DATABASE IF EXISTS PharmacyDB; -- lets the file be re-run without errors
Create database PharmacyDB;
use PharmacyDB;

create table Category(
    Category_ID INT,
    Category_Name VARCHAR(50) NOT NULL UNIQUE, -- a category must have a name, also never null
    Description VARCHAR(100),
	PRIMARY KEY (Category_ID));
    
create table Supplier(
    Supplier_ID INT,
    Supplier_Name VARCHAR(50) NOT NULL, -- name is never null, can be repeated 
    Phone VARCHAR(50),
    Address VARCHAR(100),
	PRIMARY KEY (Supplier_ID));
    
create table Employee(
    Employee_ID INT,
    Employee_Name VARCHAR(50) NOT NULL,
    Role VARCHAR(50) NOT NULL,
    PRIMARY KEY (Employee_ID));
    
create table Medicine(
    Medicine_ID INT,
    Medicine_Name VARCHAR(50) NOT NULL,
    Description VARCHAR(100),
    Sale_Price DECIMAL(10,2) NOT NULL CHECK (Sale_Price > 0), -- price must be greater than zero
    Minimum_Stock_Level INT NOT NULL CHECK (Minimum_Stock_Level >= 0), -- can never be negative
    Category_ID INT NOT NULL, -- every medicine belongs to a category
    PRIMARY KEY (Medicine_ID),
    FOREIGN KEY (Category_ID) REFERENCES Category(Category_ID));
    
create table Purchase(
    Purchase_ID INT,
    Purchase_Date DATE DEFAULT (CURRENT_DATE), -- if no date specified then use default date
    Supplier_ID INT NOT NULL, -- every purchase must be associated with a supplier
    Employee_ID INT NOT NULL, -- every purchase must be recorded by an employee
    PRIMARY KEY (Purchase_ID),
    FOREIGN KEY (Supplier_ID) REFERENCES Supplier(Supplier_ID),
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID));
    
create table Batch(
    Batch_ID INT,
    Batch_Number VARCHAR(50) NOT NULL,
    Expiration_Date DATE NOT NULL,
    Unit_Cost DECIMAL(10,2) NOT NULL CHECK (Unit_Cost > 0),
    Stock_Quantity INT NOT NULL DEFAULT 0 CHECK (Stock_Quantity >= 0), -- defaults to 0 if no quantity is provided and cannot be negative
    Medicine_ID INT NOT NULL, -- identifies which medicine this batch belongs to
    Purchase_ID INT NOT NULL, -- identifies which purchase introduced this batch
    PRIMARY KEY (Batch_ID),
    UNIQUE (Medicine_ID, Batch_Number),
    FOREIGN KEY (Medicine_ID) REFERENCES Medicine(Medicine_ID),
    FOREIGN KEY (Purchase_ID) REFERENCES Purchase(Purchase_ID));
    
create table Sale(
    Sale_ID INT,
    Sale_Date DATE DEFAULT (CURRENT_DATE), -- if no date specified then use default date
    Employee_ID INT NOT NULL, -- every sale must be associated with an employee
    PRIMARY KEY (Sale_ID),
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID));
    
create table Sale_Item(
    Sale_Item_ID INT,
    Sale_ID INT NOT NULL,
    Batch_ID INT NOT NULL,
    Quantity_Sold INT NOT NULL CHECK (Quantity_Sold > 0), -- quantity sold must be greater than zero
    Unit_Sale_Price DECIMAL(10,2) NOT NULL CHECK (Unit_Sale_Price > 0), -- must be positive
    PRIMARY KEY (Sale_Item_ID),
    FOREIGN KEY (Sale_ID) REFERENCES Sale(Sale_ID) ON DELETE CASCADE,
    FOREIGN KEY (Batch_ID) REFERENCES Batch(Batch_ID) ON DELETE RESTRICT);
    
-- inserting into 8 tables
-- categories to organize medicine 
insert into Category(Category_ID, Category_Name, Description) values
(1, 'Painkillers', 'Medicines used to relieve pain'),
(2, 'Antibiotics', 'Medicines used to treat bacterial infections'),
(3, 'Vitamins', 'Vitamin and nutritional supplements'),
(4, 'Allergy', 'Medicines used to relieve allergy symptoms'),
(5, 'Digestive', 'Medicines used for digestive problems');

-- several suppliers to the pharmacy
insert into Supplier(Supplier_ID, Supplier_Name, Phone, Address) values
(1, 'Al-Shifa Medical Supplies', '0501234567', 'Madinah, Saudi Arabia'),
(2, 'Gulf Pharma Distribution', '0552345678', 'Jeddah, Saudi Arabia'),
(3, 'HealthCare', '0563456789', 'Riyadh, Saudi Arabia'),
(4, 'MedSource Company', '0544567890', 'Dammam, Saudi Arabia'),
(5, 'PharmaLink Supplies', '0535678901', 'Makkah, Saudi Arabia');

-- different employees and roles
insert into Employee(Employee_ID, Employee_Name, Role) values
(1, 'Sara Ahmed', 'Pharmacist'),
(2, 'Mohammed Ali', 'Pharmacist'),
(3, 'Huda Saleh', 'Cashier'),
(4, 'Faisal Ashraf', 'Inventory Manager'),
(5, 'Noor Mazen', 'Cashier');

-- variety of medicine
insert into Medicine (Medicine_ID, Medicine_Name, Description, Sale_Price, Minimum_Stock_Level, Category_ID)
values
(1, 'Panadol', 'Pain relief and fever reduction', 12.50, 20, 1),
(2, 'Ibuprofen', 'Anti-inflammatory and pain relief', 15.00, 15, 1),
(3, 'Amoxicillin', 'Antibiotic for bacterial infections', 25.00, 10, 2),
(4, 'Augmentin', 'Antibiotic combination medication', 35.00, 10, 2),
(5, 'Vitamin C', 'Vitamin C dietary supplement', 18.00, 20, 3),
(6, 'Vitamin D', 'Vitamin D dietary supplement', 22.00, 15, 3),
(7, 'Loratadine', 'Antihistamine for allergy relief', 14.00, 10, 4),
(8, 'Cetirizine', 'Antihistamine for allergy symptoms', 16.00, 10, 4),
(9, 'Omeprazole', 'Medication for reducing stomach acid', 20.00, 15, 5),
(10, 'Gaviscon', 'Medication for acid reflux relief', 28.00, 10, 5),
(11, 'Aspirin', 'Pain relief and blood thinner', 10.00, 15, 1); -- low on stock and not sold yet

-- several purchases from suppliers and employees
insert into Purchase(Purchase_ID, Purchase_Date, Supplier_ID, Employee_ID) values
(1, '2026-10-01', 1, 4),
(2, '2026-10-03', 2, 1),
(3, '2026-10-05', 3, 4),
(4, '2026-10-08', 4, 2),
(5, '2026-10-10', 5, 4),
(6, '2026-10-12', 1, 2),
(7, '2026-10-15', 3, 1),
(8, '2026-10-18', 2, 4);

-- some medicine can have multiple batches
insert into Batch (Batch_ID, Batch_Number, Expiration_Date, Unit_Cost, Stock_Quantity, Medicine_ID, Purchase_ID)
values
(1, 'PAN-101', '2027-06-30', 8.00, 100, 1, 1),
(2, 'PAN-102', '2027-09-30', 8.50, 80, 1, 6),
(3, 'IBU-201', '2027-05-31', 10.00, 60, 2, 2),
(4, 'AMX-301', '2027-04-30', 17.00, 50, 3, 3),
(5, 'AMX-302', '2027-08-31', 18.00, 40, 3, 7),
(6, 'AUG-401', '2027-07-31', 25.00, 35, 4, 4),
(7, 'VTC-501', '2027-12-31', 11.00, 100, 5, 5),
(8, 'VTD-601', '2027-10-31', 14.00, 75, 6, 6),
(9, 'LOR-701', '2027-03-31', 9.00, 50, 7, 7),
(10, 'CET-801', '2027-06-30', 10.00, 45, 8, 8),
(11, 'OME-901', '2027-09-30', 13.00, 80, 9, 1),
(12, 'GAV-1001', '2027-11-30', 19.00, 40, 10, 3),
(13, 'ASP-1101', '2027-08-31', 6.00, 8, 11, 8); -- 8 units, below Aspirin's minimum of 15

-- transactions of sale
insert into Sale(Sale_ID, Sale_Date, Employee_ID) values
(1, '2026-10-20', 3),
(2, '2026-10-20', 5),
(3, '2026-10-21', 1),
(4, '2026-10-21', 3),
(5, '2026-10-22', 2),
(6, '2026-10-22', 5),
(7, '2026-10-23', 1),
(8, '2026-10-23', 3),
(9, '2026-10-24', 2),
(10, '2026-10-24', 5);

-- several items per sale and batches used across sales
insert into Sale_Item(Sale_Item_ID, Sale_ID, Batch_ID, Quantity_Sold, Unit_Sale_Price) values
(1, 1, 1, 2, 12.50), -- total would be 2 * 12.5= 25sar
(2, 1, 3, 1, 15.00),
(3, 2, 7, 3, 18.00),
(4, 2, 9, 1, 14.00),
(5, 3, 4, 2, 25.00),
(6, 3, 11, 1, 20.00),
(7, 4, 2, 2, 12.50),
(8, 4, 10, 1, 16.00),
(9, 5, 6, 1, 35.00),
(10, 5, 8, 2, 22.00),
(11, 6, 12, 1, 28.00),
(12, 7, 5, 1, 25.00),
(13, 8, 7, 2, 18.00),
(14, 9, 10, 1, 16.00),
(15, 10, 11, 2, 20.00);

-- =========================================
-- VIEWS
-- =========================================

-- full details of every item sold: who sold it, which medicine and batch, and the line total
CREATE VIEW Sale_Details AS
SELECT
    S.Sale_ID,
    S.Sale_Date,
    E.Employee_Name AS Sold_By,
    M.Medicine_Name,
    B.Batch_Number,
    SI.Quantity_Sold,
    SI.Unit_Sale_Price,
    SI.Quantity_Sold * SI.Unit_Sale_Price AS Line_Total
FROM Sale_Item SI
INNER JOIN Sale S ON SI.Sale_ID = S.Sale_ID
INNER JOIN Employee E ON S.Employee_ID = E.Employee_ID
INNER JOIN Batch B ON SI.Batch_ID = B.Batch_ID
INNER JOIN Medicine M ON B.Medicine_ID = M.Medicine_ID;

-- total stock of each medicine across all of its batches
CREATE VIEW Medicine_Stock AS
SELECT
    M.Medicine_ID,
    M.Medicine_Name,
    M.Minimum_Stock_Level,
    SUM(B.Stock_Quantity) AS Total_Stock
FROM Medicine M
INNER JOIN Batch B ON M.Medicine_ID = B.Medicine_ID
GROUP BY M.Medicine_ID, M.Medicine_Name, M.Minimum_Stock_Level;

-- =========================================
-- TRIGGER
-- =========================================

-- when an item is sold, reduce the stock of the batch it was taken from
DELIMITER //

CREATE TRIGGER reduce_stock_after_sale
AFTER INSERT ON Sale_Item
FOR EACH ROW
BEGIN
    UPDATE Batch
    SET Stock_Quantity = Stock_Quantity - NEW.Quantity_Sold
    WHERE Batch_ID = NEW.Batch_ID;
END //

DELIMITER ;
