"""Small helpers shared by the pages."""
import mysql.connector
import streamlit as st

FRIENDLY = {
    1062: "That value already exists (duplicate ID, category name, or batch number for this medicine).",
    1451: "This record is used by other records, so the database will not delete it.",
    1452: "The linked record does not exist.",
    3819: "A value breaks a CHECK rule (prices and costs must be above 0, stock cannot go below 0).",
    1406: "A text value is too long for its column.",
}


def explain(error):
    if isinstance(error, mysql.connector.Error):
        return f"{FRIENDLY.get(error.errno, 'The database rejected this.')}\n\nMySQL says: {error.msg}"
    return str(error)


def attempt(action, success=None):
    """Run a database change, then reload the page with a confirmation message."""
    try:
        result = action()
    except (mysql.connector.Error, ValueError) as error:
        st.error(explain(error))
        return
    st.session_state["flash"] = success or result
    st.rerun()


def show_flash():
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def table(df, empty="No rows to show."):
    if df.empty:
        st.info(empty)
        return
    money = {c: st.column_config.NumberColumn(format="%.2f")
             for c in df.columns if df[c].dtype.kind == "f"}
    st.dataframe(df, hide_index=True, width="stretch", column_config=money)


def download(df, name):
    if not df.empty:
        st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           f"{name}.csv", "text/csv", key=f"dl_{name}")


def pick(label, records, id_key, text, key, index=0):
    """Dropdown that shows readable text and returns the whole record."""
    lookup = {r[id_key]: r for r in records}
    ids = list(lookup)
    chosen = st.selectbox(label, ids, index=index, key=key,
                          format_func=lambda i: text(lookup[i]) if i in lookup else str(i))
    return lookup.get(chosen)
