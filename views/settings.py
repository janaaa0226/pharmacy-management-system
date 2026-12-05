import streamlit as st

import db
import ui

st.title("⚙️ Reset database")
cfg = db.config()
st.write(f"Connected to **{cfg['host']}:{cfg['port']}** as **{cfg['user']}**.")
st.warning("This drops PharmacyDB and rebuilds it from sql/main.sql. Everything you added is lost.")
sure = st.checkbox("I understand, reset to the sample data")
if st.button("Reset database", disabled=not sure, type="primary"):
    def reset():
        db.reset_database()
        st.session_state.pop("sale_cart", None)
        st.session_state.pop("purchase_cart", None)
    ui.attempt(reset, "PharmacyDB was rebuilt with the sample data.")
