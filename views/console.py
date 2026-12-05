import mysql.connector
import streamlit as st

import db
import ui

st.title("⌨️ SQL console")
st.caption("Write your own read-only query. Use the other pages to change data.")
text = st.text_area("SQL", "SELECT * FROM Medicine_Stock\nORDER BY Total_Stock;", height=180)
if st.button("Run query", type="primary"):
    statements = db.split_sql(text)
    if len(statements) != 1:
        st.error("Enter exactly one statement.")
    elif statements[0].split()[0].upper() not in ("SELECT", "WITH", "SHOW", "DESCRIBE", "EXPLAIN") \
            and not statements[0].startswith("("):
        st.error("Only SELECT, WITH, SHOW, DESCRIBE and EXPLAIN are allowed here.")
    elif any(word in " ".join(statements[0].upper().split()) for word in ("INTO OUTFILE", "INTO DUMPFILE")):
        st.error("Writing files from the console is not allowed.")
    else:
        try:
            with db.transaction(commit=False, read_only=True) as cur:
                cur.execute(statements[0])
                result = db.frame(cur)
            ui.table(result, "The query returned no rows.")
            st.caption(f"{len(result)} row(s)")
            ui.download(result, "query_result")
        except mysql.connector.Error as error:
            st.error(ui.explain(error))
