import datetime as dt

import pandas as pd
import streamlit as st

import db
import services
import ui

st.title("🚚 Purchases")
new, history = st.tabs(["Record a purchase", "Purchase history"])
cart = st.session_state.setdefault("purchase_cart", [])

with new:
    suppliers = db.fetch("SELECT * FROM Supplier ORDER BY Supplier_Name")
    employees = db.fetch("SELECT * FROM Employee ORDER BY Employee_Name")
    medicines = db.fetch("SELECT * FROM Medicine ORDER BY Medicine_Name")
    if not (suppliers and employees and medicines):
        st.info("Add a supplier, an employee and a medicine first.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            supplier = ui.pick("Supplier", suppliers, "Supplier_ID", lambda s: s["Supplier_Name"], "pur_sup")
        with c2:
            employee = ui.pick("Recorded by", employees, "Employee_ID",
                               lambda e: f"{e['Employee_Name']} ({e['Role']})", "pur_emp")
        purchase_date = c3.date_input("Purchase date", dt.date.today(), max_value=dt.date.today())

        st.subheader("Add a batch")
        with st.form("batch_line", clear_on_submit=True):
            medicine = ui.pick("Medicine", medicines, "Medicine_ID", lambda m: m["Medicine_Name"], "pur_med")
            c1, c2, c3, c4 = st.columns(4)
            number = c1.text_input("Batch number", max_chars=50)
            expiry = c2.date_input("Expiration date", dt.date.today() + dt.timedelta(days=365),
                                   max_value=dt.date(2100, 1, 1))
            cost = c3.number_input("Unit cost (SAR)", 0.01, value=10.0, step=0.5)
            quantity = c4.number_input("Quantity", 1, value=10, step=1)
            if st.form_submit_button("Add batch"):
                if not number.strip():
                    st.error("Enter the batch number.")
                elif expiry <= purchase_date:
                    st.error("The batch must expire after the purchase date.")
                else:
                    cart.append({"medicine_id": medicine["Medicine_ID"], "Medicine": medicine["Medicine_Name"],
                                 "number": number.strip(), "expiry": expiry,
                                 "cost": float(cost), "quantity": int(quantity)})
        if cart:
            df = pd.DataFrame(cart).drop(columns="medicine_id")
            ui.table(df)
            st.metric("Purchase total (SAR)", f"{(df.cost * df.quantity).sum():.2f}")
            a, b = st.columns(2)
            if b.button("Clear batches", width="stretch"):
                cart.clear()
                st.rerun()
            if a.button("Save purchase", type="primary", width="stretch"):
                def save():
                    message = services.record_purchase(supplier["Supplier_ID"], employee["Employee_ID"],
                                                       purchase_date, cart)
                    cart.clear()
                    return message
                ui.attempt(save)

with history:
    df = db.query("""
        SELECT P.Purchase_ID, P.Purchase_Date, S.Supplier_Name, E.Employee_Name,
               M.Medicine_Name, B.Batch_Number, B.Unit_Cost, B.Stock_Quantity AS Units_Remaining
        FROM Purchase P
        INNER JOIN Supplier S ON P.Supplier_ID = S.Supplier_ID
        INNER JOIN Employee E ON P.Employee_ID = E.Employee_ID
        LEFT JOIN Batch B ON B.Purchase_ID = P.Purchase_ID
        LEFT JOIN Medicine M ON B.Medicine_ID = M.Medicine_ID
        ORDER BY P.Purchase_ID DESC""")
    ui.table(df)
    ui.download(df, "purchases")
