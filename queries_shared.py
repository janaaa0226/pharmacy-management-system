"""Queries used by more than one page."""

# LEFT JOIN + COALESCE so that a medicine with no batches still shows up with 0 stock.
STOCK = """
SELECT M.Medicine_ID, M.Medicine_Name, C.Category_Name, M.Sale_Price, M.Minimum_Stock_Level,
       COALESCE(SUM(B.Stock_Quantity), 0) AS Total_Stock,
       COALESCE(SUM(CASE WHEN B.Expiration_Date >= CURRENT_DATE THEN B.Stock_Quantity ELSE 0 END), 0) AS Sellable_Stock
FROM Medicine M
INNER JOIN Category C ON M.Category_ID = C.Category_ID
LEFT JOIN Batch B ON M.Medicine_ID = B.Medicine_ID
GROUP BY M.Medicine_ID, M.Medicine_Name, C.Category_Name, M.Sale_Price, M.Minimum_Stock_Level
"""

# FR7: at or below the minimum level, counting only stock that has not expired.
LOW_STOCK = f"SELECT * FROM ({STOCK}) S WHERE Sellable_Stock <= Minimum_Stock_Level ORDER BY Medicine_Name"

# FR8: expired and soon-to-expire batches that still have units on the shelf.
EXPIRING = """
SELECT B.Batch_ID, M.Medicine_Name, B.Batch_Number, B.Expiration_Date, B.Stock_Quantity,
       DATEDIFF(B.Expiration_Date, CURRENT_DATE) AS Days_Left,
       IF(B.Expiration_Date < CURRENT_DATE, 'Expired', 'Expiring soon') AS Status
FROM Batch B INNER JOIN Medicine M ON B.Medicine_ID = M.Medicine_ID
WHERE B.Stock_Quantity > 0 AND B.Expiration_Date <= DATE_ADD(CURRENT_DATE, INTERVAL %s DAY)
ORDER BY B.Expiration_Date
"""
