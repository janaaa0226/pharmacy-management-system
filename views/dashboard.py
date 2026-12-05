import streamlit as st

import db
import ui
from queries_shared import EXPIRING, LOW_STOCK

st.title("💊 Pharmacy dashboard")

totals = db.fetch("""
SELECT (SELECT COALESCE(SUM(Quantity_Sold * Unit_Sale_Price), 0) FROM Sale_Item) AS revenue,
       (SELECT COUNT(*) FROM Sale) AS sales,
       (SELECT COUNT(*) FROM Medicine) AS medicines,
       (SELECT COALESCE(SUM(Stock_Quantity), 0) FROM Batch) AS units""")[0]
a, b, c, d = st.columns(4)
a.metric("Total revenue (SAR)", f"{totals['revenue']:,.2f}", border=True)
b.metric("Sales", totals["sales"], border=True)
c.metric("Medicines", totals["medicines"], border=True)
d.metric("Units in stock", f"{totals['units']:,}", border=True)

with st.container():
    st.subheader("Low stock")
    st.caption("Non-expired stock at or below the minimum level")
    ui.table(db.query(LOW_STOCK)[["Medicine_Name", "Sellable_Stock", "Minimum_Stock_Level"]],
             "All medicines are above their minimum level.")
with st.container():
    st.subheader("Expired or expiring")
    days = st.slider("Look ahead (days)", 30, 365, 120, step=30)
    ui.table(db.query(EXPIRING, (days,))[["Medicine_Name", "Batch_Number", "Expiration_Date",
                                          "Stock_Quantity", "Status"]],
             f"Nothing expires in the next {days} days.")

st.subheader("Revenue per medicine (SAR)")
revenue = db.query("""
SELECT M.Medicine_Name, SUM(SI.Quantity_Sold * SI.Unit_Sale_Price) AS Revenue
FROM Sale_Item SI
INNER JOIN Batch B ON SI.Batch_ID = B.Batch_ID
INNER JOIN Medicine M ON B.Medicine_ID = M.Medicine_ID
GROUP BY M.Medicine_ID, M.Medicine_Name ORDER BY Revenue DESC""")
if revenue.empty:
    st.info("No sales yet.")
else:
    st.bar_chart(revenue, x="Medicine_Name", y="Revenue", horizontal=True, sort="-Revenue",
                 x_label="", y_label="Revenue (SAR)")
