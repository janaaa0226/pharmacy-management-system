import datetime as dt

import pandas as pd
import streamlit as st

import db
import services
import ui
from queries_shared import STOCK

st.title("🧾 Sales")
new, history, remove = st.tabs(["New sale", "Sales history", "Delete a sale"])
cart = st.session_state.setdefault("sale_cart", [])

with new:
    employees = db.fetch("SELECT * FROM Employee ORDER BY Employee_Name")
    stock = db.fetch(f"SELECT * FROM ({STOCK}) S WHERE Sellable_Stock > 0 ORDER BY Medicine_Name")
    if not employees or not stock:
        st.info("You need at least one employee and one medicine in stock.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            employee = ui.pick("Employee", employees, "Employee_ID",
                               lambda e: f"{e['Employee_Name']} ({e['Role']})", "sale_emp")
        sale_date = c2.date_input("Sale date", dt.date.today(), max_value=dt.date.today())

        c1, c2, c3 = st.columns([3, 1, 1], vertical_alignment="bottom")
        with c1:
            medicine = ui.pick("Medicine", stock, "Medicine_ID",
                               lambda m: f"{m['Medicine_Name']} - {m['Sale_Price']:.2f} SAR "
                                         f"({m['Sellable_Stock']} available)", "sale_med")
        quantity = c2.number_input("Quantity", 1, step=1, key="sale_qty")
        if c3.button("Add to sale", width="stretch"):
            already = sum(l["quantity"] for l in cart if l["medicine_id"] == medicine["Medicine_ID"])
            if already + quantity > medicine["Sellable_Stock"]:
                st.error(f"Only {medicine['Sellable_Stock']} non-expired units are available.")
            else:
                cart.append({"medicine_id": medicine["Medicine_ID"], "Medicine": medicine["Medicine_Name"],
                             "quantity": int(quantity), "price": medicine["Sale_Price"]})

        if cart:
            df = pd.DataFrame(cart)
            df["total"] = df.quantity * df.price
            ui.table(df[["Medicine", "quantity", "price", "total"]])
            st.metric("Sale total (SAR)", f"{df.total.sum():.2f}")
            a, b = st.columns(2)
            if b.button("Clear items", width="stretch"):
                cart.clear()
                st.rerun()
            if a.button("Complete sale", type="primary", width="stretch"):
                def save():
                    message = services.record_sale(employee["Employee_ID"], sale_date, cart)
                    cart.clear()
                    return message
                ui.attempt(save)
        st.caption("Stock is taken from the batch that expires first. Expired batches are never sold.")

with history:
    details = db.query("SELECT * FROM Sale_Details ORDER BY Sale_ID DESC")
    search = st.text_input("Search by medicine, employee or batch")
    if search:
        text = details[["Medicine_Name", "Sold_By", "Batch_Number"]].astype(str).agg(" ".join, axis=1)
        details = details[text.str.contains(search, case=False, regex=False)]
    ui.table(details)
    ui.download(details, "sale_details")

with remove:
    sales = db.fetch("""
        SELECT S.Sale_ID, S.Sale_Date, E.Employee_Name,
               COALESCE(SUM(SI.Quantity_Sold * SI.Unit_Sale_Price), 0) AS Total
        FROM Sale S INNER JOIN Employee E ON S.Employee_ID = E.Employee_ID
        LEFT JOIN Sale_Item SI ON S.Sale_ID = SI.Sale_ID
        GROUP BY S.Sale_ID, S.Sale_Date, E.Employee_Name ORDER BY S.Sale_ID DESC""")
    if not sales:
        st.info("No sales to delete.")
    else:
        sale = ui.pick("Sale", sales, "Sale_ID",
                       lambda s: f"#{s['Sale_ID']} - {s['Sale_Date']} - {s['Employee_Name']} - {s['Total']:.2f} SAR",
                       "del_sale")
        ui.table(db.query("SELECT * FROM Sale_Details WHERE Sale_ID = %s", (sale["Sale_ID"],)))
        restock = st.checkbox("Return the units to stock", value=True)
        sure = st.checkbox("I want to delete this sale and its items", key=f"sure_{sale['Sale_ID']}")
        if st.button("Delete sale", disabled=not sure):
            ui.attempt(lambda: services.delete_sale(sale["Sale_ID"], restock))
