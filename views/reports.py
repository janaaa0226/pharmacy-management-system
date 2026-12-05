import datetime as dt

import streamlit as st

import db
import ui

st.title("📈 Reports for a period")
bounds = db.fetch("""SELECT LEAST(COALESCE((SELECT MIN(Sale_Date) FROM Sale), CURRENT_DATE),
                              COALESCE((SELECT MIN(Purchase_Date) FROM Purchase), CURRENT_DATE)) AS first""")[0]
c1, c2 = st.columns(2)
start = c1.date_input("From", bounds["first"])
end = c2.date_input("To", dt.date.today())
if start > end:
    st.error("'From' must be on or before 'To'.")
    st.stop()
period = (start, end)

sales = db.query("SELECT * FROM Sale_Details WHERE Sale_Date BETWEEN %s AND %s ORDER BY Sale_Date, Sale_ID", period)
purchases = db.query("""
    SELECT P.Purchase_ID, P.Purchase_Date, S.Supplier_Name, E.Employee_Name,
           COUNT(B.Batch_ID) AS Batches
    FROM Purchase P
    INNER JOIN Supplier S ON P.Supplier_ID = S.Supplier_ID
    INNER JOIN Employee E ON P.Employee_ID = E.Employee_ID
    LEFT JOIN Batch B ON B.Purchase_ID = P.Purchase_ID
    WHERE P.Purchase_Date BETWEEN %s AND %s
    GROUP BY P.Purchase_ID, P.Purchase_Date, S.Supplier_Name, E.Employee_Name
    ORDER BY P.Purchase_Date""", period)

a, b, c = st.columns(3)
a.metric("Revenue (SAR)", f"{sales.Line_Total.sum() if not sales.empty else 0:,.2f}", border=True)
b.metric("Units sold", int(sales.Quantity_Sold.sum()) if not sales.empty else 0, border=True)
c.metric("Purchases", len(purchases), border=True)

if not sales.empty:
    st.subheader("Daily revenue (SAR)")
    daily = sales.groupby("Sale_Date", as_index=False).Line_Total.sum()
    daily["Day"] = daily.Sale_Date.astype(str)
    st.bar_chart(daily, x="Day", y="Line_Total", x_label="", y_label="SAR")
    st.subheader("By medicine")
    ui.table(sales.groupby("Medicine_Name", as_index=False)[["Quantity_Sold", "Line_Total"]].sum()
             .sort_values("Line_Total", ascending=False))
st.subheader("Sales in this period")
ui.table(sales, "No sales in this period.")
ui.download(sales, "sales_report")
st.subheader("Purchases in this period")
ui.table(purchases, "No purchases in this period.")
ui.download(purchases, "purchase_report")
