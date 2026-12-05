import streamlit as st

import db
import ui
from queries_shared import EXPIRING, LOW_STOCK, STOCK

st.title("📦 Inventory")
stock, low, batches, expiry = st.tabs(["Stock by medicine", "Low stock", "Batches", "Expiry"])

with stock:
    df = db.query(STOCK + " ORDER BY M.Medicine_Name")
    ui.table(df)
    ui.download(df, "stock")
with low:
    st.caption("Non-expired stock at or below the minimum level.")
    ui.table(db.query(LOW_STOCK), "No medicine is low on stock.")
with batches:
    df = db.query("""
        SELECT B.Batch_ID, M.Medicine_Name, B.Batch_Number, B.Expiration_Date, B.Unit_Cost,
               B.Stock_Quantity, B.Unit_Cost * B.Stock_Quantity AS Stock_Value, B.Purchase_ID
        FROM Batch B INNER JOIN Medicine M ON B.Medicine_ID = M.Medicine_ID
        ORDER BY M.Medicine_Name, B.Expiration_Date""")
    chosen = st.multiselect("Filter by medicine", sorted(df.Medicine_Name.unique()))
    if chosen:
        df = df[df.Medicine_Name.isin(chosen)]
    ui.table(df)
    st.metric("Stock value at cost (SAR)", f"{df.Stock_Value.sum():,.2f}")
with expiry:
    days = st.number_input("Show batches expiring within (days)", 0, 3650, 180, step=30)
    ui.table(db.query(EXPIRING, (int(days),)), "No batches in this window.")
