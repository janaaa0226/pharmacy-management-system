"""Pharmacy Inventory and Sales Management System - Streamlit interface.

Run with:  streamlit run app.py
"""
import mysql.connector
import streamlit as st

import db
import ui

st.set_page_config(page_title="Pharmacy System", page_icon="💊", layout="wide")


def connection_screen(error):
    st.title("Connect to MySQL")
    if error.errno == 1049:
        st.warning("Connected to MySQL, but PharmacyDB does not exist yet.")
        if st.button("Create PharmacyDB from sql/main.sql", type="primary"):
            ui.attempt(db.reset_database, "Database created with the sample data.")
        return
    st.error(f"Could not connect: {error.msg}")
    st.write("Use the same details as your connection in MySQL Workbench.")
    cfg = db.config()
    with st.form("connect"):
        host = st.text_input("Host", cfg["host"])
        port = st.number_input("Port", 1, 65535, int(cfg["port"]))
        user = st.text_input("User", cfg["user"])
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Connect", type="primary"):
            st.session_state["db_config"] = dict(host=host, port=int(port), user=user, password=password)
            st.rerun()


try:
    db.connect().close()
except mysql.connector.Error as error:
    connection_screen(error)
    st.stop()

page = st.navigation({
    "Overview": [st.Page("views/dashboard.py", title="Dashboard", icon="📊", default=True)],
    "Daily work": [
        st.Page("views/sales.py", title="Sales", icon="🧾"),
        st.Page("views/purchases.py", title="Purchases", icon="🚚"),
        st.Page("views/inventory.py", title="Inventory", icon="📦"),
    ],
    "Manage": [
        st.Page("views/medicines.py", title="Medicines", icon="💊"),
        st.Page("views/records.py", title="Categories, suppliers, staff", icon="🗂️"),
    ],
    "Database": [
        st.Page("views/reports.py", title="Reports", icon="📈"),
        st.Page("views/query_library.py", title="Query library", icon="📚"),
        st.Page("views/console.py", title="SQL console", icon="⌨️"),
        st.Page("views/settings.py", title="Reset database", icon="⚙️"),
    ],
})
ui.show_flash()
page.run()
