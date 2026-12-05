import streamlit as st

import db
import ui

# table: (id column, name column, [(column, label, max length, required)])
TABLES = {
    "Category": ("Category_ID", "Category_Name",
                 [("Category_Name", "Name", 50, True), ("Description", "Description", 100, False)]),
    "Supplier": ("Supplier_ID", "Supplier_Name",
                 [("Supplier_Name", "Name", 50, True), ("Phone", "Phone", 50, False),
                  ("Address", "Address", 100, False)]),
    "Employee": ("Employee_ID", "Employee_Name",
                 [("Employee_Name", "Name", 50, True), ("Role", "Role", 50, True)]),
}

st.title("🗂️ Categories, suppliers and staff")
choice = st.segmented_control("Table", list(TABLES), default="Category", required=True)
id_col, name_col, fields = TABLES[choice]
records = db.fetch(f"SELECT * FROM {choice} ORDER BY {id_col}")
browse, add, edit, remove = st.tabs(["View and search", "Add", "Edit", "Delete"])


def inputs(prefix, current=None):
    return {col: st.text_input(label + (" *" if required else ""), (current or {}).get(col) or "",
                               max_chars=size, key=f"{prefix}_{col}").strip() or None
            for col, label, size, required in fields}


def check(values):
    for col, label, _, required in fields:
        if required and not values[col]:
            raise ValueError(f"{label} is required.")


with browse:
    df = db.query(f"SELECT * FROM {choice} ORDER BY {id_col}")
    search = st.text_input("Search", key=f"search_{choice}")
    if search:
        text = df.fillna("").astype(str).agg(" ".join, axis=1)
        df = df[text.str.contains(search, case=False, regex=False)]
    ui.table(df)
    ui.download(df, choice.lower())

with add:
    with st.form(f"add_{choice}", clear_on_submit=False):
        values = inputs(f"add_{choice}")
        if st.form_submit_button(f"Add {choice.lower()}", type="primary"):
            def save():
                check(values)
                with db.transaction() as cur:
                    new_id = db.next_id(cur, choice, id_col)
                    columns = [id_col, *values]
                    cur.execute(f"INSERT INTO {choice} ({', '.join(columns)}) "
                                f"VALUES ({', '.join(['%s'] * len(columns))})", (new_id, *values.values()))
                return f"{choice} added with ID {new_id}."
            ui.attempt(save)

with edit:
    if records:
        current = ui.pick("Record to edit", records, id_col, lambda r: r[name_col], f"edit_{choice}")
        rid = current[id_col]
        with st.form(f"edit_{choice}_{rid}"):
            values = inputs(f"edit_{choice}_{rid}", current)
            if st.form_submit_button("Save changes", type="primary"):
                def save():
                    check(values)
                    db.execute(f"UPDATE {choice} SET {', '.join(f'{c}=%s' for c in values)} WHERE {id_col}=%s",
                               (*values.values(), rid))
                    return f"{choice} updated."
                ui.attempt(save)

with remove:
    if records:
        target = ui.pick("Record to delete", records, id_col, lambda r: r[name_col], f"del_{choice}")
        st.caption("Records that other tables refer to cannot be deleted.")
        sure = st.checkbox("Yes, delete it", key=f"sure_{choice}_{target[id_col]}")
        if st.button("Delete", disabled=not sure):
            ui.attempt(lambda: db.execute(f"DELETE FROM {choice} WHERE {id_col}=%s", (target[id_col],)),
                       f"{target[name_col]} deleted.")
