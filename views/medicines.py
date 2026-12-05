import streamlit as st

import db
import ui
from queries_shared import STOCK

st.title("💊 Medicines")
browse, add, edit, remove = st.tabs(["Search", "Add", "Edit", "Delete"])
categories = db.fetch("SELECT * FROM Category ORDER BY Category_Name")
medicines = db.fetch("SELECT * FROM Medicine ORDER BY Medicine_Name")


def medicine_fields(prefix, current=None):
    m = current or {}
    name = st.text_input("Name", m.get("Medicine_Name", ""), max_chars=50, key=f"{prefix}_name")
    description = st.text_input("Description", m.get("Description") or "", max_chars=100, key=f"{prefix}_desc")
    c1, c2, c3 = st.columns(3)
    price = c1.number_input("Sale price (SAR)", 0.01, value=float(m.get("Sale_Price", 10.0)),
                            step=0.5, key=f"{prefix}_price")
    minimum = c2.number_input("Minimum stock level", 0, value=int(m.get("Minimum_Stock_Level", 10)),
                              key=f"{prefix}_min")
    ids = [c["Category_ID"] for c in categories]
    with c3:
        category = ui.pick("Category", categories, "Category_ID", lambda c: c["Category_Name"], f"{prefix}_cat",
                           ids.index(m["Category_ID"]) if m else 0)
    return name.strip(), description.strip() or None, float(price), int(minimum), category


with browse:
    c1, c2 = st.columns(2)
    search = c1.text_input("Search name or description")
    selected = c2.multiselect("Category", [c["Category_Name"] for c in categories])
    low, high = st.slider("Price range (SAR)", 0.0,
                          float(max([m["Sale_Price"] for m in medicines], default=100)) + 1,
                          (0.0, float(max([m["Sale_Price"] for m in medicines], default=100)) + 1))
    sql = f"""SELECT S.*, M2.Description FROM ({STOCK}) S
              INNER JOIN Medicine M2 ON M2.Medicine_ID = S.Medicine_ID
              WHERE (S.Medicine_Name LIKE %s OR M2.Description LIKE %s) AND S.Sale_Price BETWEEN %s AND %s"""
    params = [f"%{search}%", f"%{search}%", low, high]
    if selected:
        sql += f" AND S.Category_Name IN ({','.join(['%s'] * len(selected))})"
        params += selected
    df = db.query(sql + " ORDER BY S.Medicine_Name", tuple(params))
    ui.table(df, "No medicine matches.")
    ui.download(df, "medicines")

with add:
    if not categories:
        st.info("Add a category first.")
    else:
        with st.form("add_medicine"):
            name, description, price, minimum, category = medicine_fields("add")
            if st.form_submit_button("Add medicine", type="primary"):
                def save():
                    if not name:
                        raise ValueError("Enter the medicine name.")
                    with db.transaction() as cur:
                        new_id = db.next_id(cur, "Medicine", "Medicine_ID")
                        cur.execute("""INSERT INTO Medicine (Medicine_ID, Medicine_Name, Description, Sale_Price,
                                       Minimum_Stock_Level, Category_ID) VALUES (%s,%s,%s,%s,%s,%s)""",
                                    (new_id, name, description, price, minimum, category["Category_ID"]))
                    return f"{name} added with ID {new_id}. Record a purchase to give it stock."
                ui.attempt(save)

with edit:
    if medicines:
        current = ui.pick("Medicine to edit", medicines, "Medicine_ID", lambda m: m["Medicine_Name"], "edit_pick")
        mid = current["Medicine_ID"]
        with st.form(f"edit_{mid}"):
            name, description, price, minimum, category = medicine_fields(f"edit{mid}", current)
            if st.form_submit_button("Save changes", type="primary"):
                def save():
                    if not name:
                        raise ValueError("Enter the medicine name.")
                    db.execute("""UPDATE Medicine SET Medicine_Name=%s, Description=%s, Sale_Price=%s,
                                  Minimum_Stock_Level=%s, Category_ID=%s WHERE Medicine_ID=%s""",
                               (name, description, price, minimum, category["Category_ID"], mid))
                    return f"{name} updated. Past sales keep their original price."
                ui.attempt(save)

with remove:
    if medicines:
        target = ui.pick("Medicine to delete", medicines, "Medicine_ID", lambda m: m["Medicine_Name"], "del_pick")
        st.caption("A medicine that has batches cannot be deleted (ON DELETE RESTRICT).")
        sure = st.checkbox("Yes, delete it", key=f"sure_m{target['Medicine_ID']}")
        if st.button("Delete medicine", disabled=not sure):
            ui.attempt(lambda: db.execute("DELETE FROM Medicine WHERE Medicine_ID=%s", (target["Medicine_ID"],)),
                       f"{target['Medicine_Name']} deleted.")
