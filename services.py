"""Business rules for operations that change several rows at once."""
import datetime as dt

import db


def record_sale(employee_id, sale_date, lines):
    """lines: [{'medicine_id', 'quantity'}]. Takes stock from the earliest-expiring batch first.

    The trigger reduce_stock_after_sale lowers Batch.Stock_Quantity, so we only insert rows.
    """
    if not lines:
        raise ValueError("Add at least one item to the sale.")
    if sale_date > dt.date.today():
        raise ValueError("The sale date cannot be in the future.")
    wanted = {}
    for line in lines:
        if line["quantity"] <= 0:
            raise ValueError("Quantity must be greater than zero.")
        wanted[line["medicine_id"]] = wanted.get(line["medicine_id"], 0) + line["quantity"]

    with db.transaction() as cur:
        sale_id = db.next_id(cur, "Sale", "Sale_ID")
        cur.execute("INSERT INTO Sale (Sale_ID, Sale_Date, Employee_ID) VALUES (%s, %s, %s)",
                    (sale_id, sale_date, employee_id))
        item_id = db.next_id(cur, "Sale_Item", "Sale_Item_ID")
        total = 0.0
        for medicine_id, quantity in wanted.items():
            medicine = db.rows(cur, "SELECT Medicine_Name, Sale_Price FROM Medicine WHERE Medicine_ID = %s",
                               (medicine_id,))[0]
            batches = db.rows(cur, """
                SELECT Batch_ID, Stock_Quantity FROM Batch
                WHERE Medicine_ID = %s AND Stock_Quantity > 0
                  AND Expiration_Date >= GREATEST(CAST(%s AS DATE), CURRENT_DATE)
                ORDER BY Expiration_Date, Batch_ID FOR UPDATE""", (medicine_id, sale_date))
            available = sum(b["Stock_Quantity"] for b in batches)
            if quantity > available:
                raise ValueError(f"Not enough non-expired stock of {medicine['Medicine_Name']}: "
                                 f"requested {quantity}, available {available}.")
            for batch in batches:
                take = min(quantity, batch["Stock_Quantity"])
                if take == 0:
                    break
                cur.execute("""INSERT INTO Sale_Item
                    (Sale_Item_ID, Sale_ID, Batch_ID, Quantity_Sold, Unit_Sale_Price)
                    VALUES (%s, %s, %s, %s, %s)""",
                    (item_id, sale_id, batch["Batch_ID"], take, medicine["Sale_Price"]))
                item_id += 1
                quantity -= take
                total += take * medicine["Sale_Price"]
    return f"Sale #{sale_id} recorded. Total: {total:.2f} SAR. Stock was updated by the trigger."


def delete_sale(sale_id, restock):
    """ON DELETE CASCADE removes the items. Cascades fire no triggers, so restocking is done here."""
    with db.transaction() as cur:
        if restock:
            cur.execute("""
                UPDATE Batch B INNER JOIN (
                    SELECT Batch_ID, SUM(Quantity_Sold) AS Qty FROM Sale_Item
                    WHERE Sale_ID = %s GROUP BY Batch_ID) X ON B.Batch_ID = X.Batch_ID
                SET B.Stock_Quantity = B.Stock_Quantity + X.Qty""", (sale_id,))
        cur.execute("DELETE FROM Sale WHERE Sale_ID = %s", (sale_id,))
        if cur.rowcount == 0:
            raise ValueError("That sale no longer exists.")
    return f"Sale #{sale_id} deleted" + (" and its units returned to stock." if restock else ".")


def record_purchase(supplier_id, employee_id, purchase_date, batches):
    """A purchase and all of its batches are saved together."""
    if not batches:
        raise ValueError("Add at least one batch to the purchase.")
    if purchase_date > dt.date.today():
        raise ValueError("The purchase date cannot be in the future.")
    with db.transaction() as cur:
        purchase_id = db.next_id(cur, "Purchase", "Purchase_ID")
        cur.execute("""INSERT INTO Purchase (Purchase_ID, Purchase_Date, Supplier_ID, Employee_ID)
                       VALUES (%s, %s, %s, %s)""", (purchase_id, purchase_date, supplier_id, employee_id))
        batch_id = db.next_id(cur, "Batch", "Batch_ID")
        for b in batches:
            if b["expiry"] <= purchase_date:
                raise ValueError(f"Batch {b['number']} expires on or before the purchase date.")
            cur.execute("""INSERT INTO Batch (Batch_ID, Batch_Number, Expiration_Date, Unit_Cost,
                           Stock_Quantity, Medicine_ID, Purchase_ID) VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (batch_id, b["number"], b["expiry"], b["cost"], b["quantity"],
                         b["medicine_id"], purchase_id))
            batch_id += 1
    return f"Purchase #{purchase_id} recorded with {len(batches)} batch(es)."
