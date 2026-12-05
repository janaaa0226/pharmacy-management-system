import mysql.connector
import streamlit as st

import db
import ui

st.title("📚 Query library")
st.caption("Every statement in sql/queries.sql, read straight from the file.")
library = db.load_query_library()
section = st.selectbox("Section", list(library))
items = library[section]
changes = any(sql.split()[0].upper() in ("INSERT", "UPDATE", "DELETE") for _, sql in items)


def sentence(text):
    return text[:1].upper() + text[1:]


if not changes:
    run_all = st.toggle("Run every query in this section")
    for number, (title, sql) in enumerate(items, 1):
        with st.container(border=True):
            st.markdown(f"**{number}. {sentence(title)}**")
            st.code(sql, language="sql")
            key = f"{section}_{number}"
            if st.button("Run", key=key) or run_all:
                try:
                    result = db.query(sql)
                    ui.table(result, "The query ran and returned no rows.")
                    st.caption(f"{len(result)} row(s)")
                except mysql.connector.Error as error:
                    st.error(ui.explain(error))
else:
    st.info("These statements change data and depend on each other, so they run together, in order, "
            "inside one transaction.")
    for number, (title, sql) in enumerate(items, 1):
        with st.expander(f"{number}. {sentence(title)}"):
            st.code(sql, language="sql")
    keep = st.radio("Mode", ["Preview (undo afterwards)", "Apply permanently"], horizontal=True) == "Apply permanently"
    if st.button("Run the script", type="primary"):
        try:
            outputs = []
            with db.transaction(commit=keep) as cur:
                for title, sql in items:
                    cur.execute(sql)
                    result = db.frame(cur) if cur.description else f"{cur.rowcount} row(s) affected"
                    outputs.append((title, sql, result))
            for title, sql, result in outputs:
                st.markdown(f"**{sentence(title)}**")
                st.code(sql, language="sql")
                if isinstance(result, str):
                    st.write(result)
                else:
                    ui.table(result, "No rows: the sale items were removed by the cascade.")
            st.success("Changes saved." if keep else "Preview finished. All changes were undone.")
        except mysql.connector.Error as error:
            st.error(ui.explain(error) + "\n\nNothing was changed. If these rows already exist "
                     "from an earlier run, use the Reset database page.")
