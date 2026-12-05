"""Everything that talks to MySQL lives here."""
import os
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

import mysql.connector
import pandas as pd
import streamlit as st

DB_NAME = "PharmacyDB"
SQL_DIR = Path(__file__).parent / "sql"


def config():
    """Connection settings: sidebar form > .streamlit/secrets.toml > environment > defaults."""
    cfg = {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
    }
    try:
        cfg.update(dict(st.secrets["mysql"]))
    except Exception:  # no secrets file, which is fine
        pass
    cfg.update(st.session_state.get("db_config", {}))
    return cfg


def connect(database=DB_NAME):
    extra = {"database": database} if database else {}
    return mysql.connector.connect(**config(), **extra, connection_timeout=5)


@contextmanager
def transaction(commit=True, read_only=False):
    """All statements inside the block succeed together or are all undone."""
    conn = connect()
    try:
        conn.start_transaction(readonly=read_only)
        cur = conn.cursor(dictionary=True)
        yield cur
        if commit:
            conn.commit()
        else:
            conn.rollback()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _clean(value):
    if isinstance(value, Decimal):
        return int(value) if value.as_tuple().exponent == 0 else float(value)
    return value


def rows(cur, sql, params=()):
    cur.execute(sql, params)
    return [{k: _clean(v) for k, v in r.items()} for r in cur.fetchall()]


def frame(cur):
    """Turn the result of the last statement into a table (keeps headers when empty)."""
    columns = [c[0] for c in cur.description]
    data = [{k: _clean(v) for k, v in r.items()} for r in cur.fetchall()]
    return pd.DataFrame(data, columns=columns)


def fetch(sql, params=()):
    with transaction() as cur:
        return rows(cur, sql, params)


def query(sql, params=()):
    with transaction() as cur:
        cur.execute(sql, params or None)
        return frame(cur)


def execute(sql, params=()):
    with transaction() as cur:
        cur.execute(sql, params)
        return cur.rowcount


def next_id(cur, table, column):
    """The schema has no AUTO_INCREMENT, so the app picks the next free ID."""
    return int(rows(cur, f"SELECT COALESCE(MAX({column}), 0) + 1 AS n FROM {table} FOR UPDATE")[0]["n"])


def split_sql(text):
    """Split a .sql script into statements. Handles comments, quotes and DELIMITER."""
    statements, buf, delimiter, quote, i = [], [], ";", None, 0

    def flush():
        stmt = "".join(buf).strip()
        if stmt:
            statements.append(stmt)
        buf.clear()

    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == "\\" and i + 1 < len(text):
                buf.append(text[i + 1])
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "'\"`":
            quote = ch
            buf.append(ch)
        elif text.startswith("--", i) or ch == "#":
            end = text.find("\n", i)
            i = len(text) if end == -1 else end
            continue
        elif (i == 0 or text[i - 1] == "\n") and text[i:i + 10].upper() == "DELIMITER ":
            end = text.find("\n", i)
            end = len(text) if end == -1 else end
            delimiter = text[i + 10:end].strip()
            i = end
            continue
        elif text.startswith(delimiter, i):
            flush()
            i += len(delimiter)
            continue
        else:
            buf.append(ch)
        i += 1
    flush()
    return statements


def load_query_library():
    """Read queries.sql into {section: [(title, sql), ...]} so the file stays the single source."""
    sections, section, title, buf = {}, "OTHER", "", []
    lines = (SQL_DIR / "queries.sql").read_text(encoding="utf-8-sig").splitlines()
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("--"):
            text = s.lstrip("- ").strip()
            if text.startswith("="):
                continue
            if i and lines[i - 1].strip().startswith("-- ====="):
                if not text.startswith("("):
                    section, title = text, ""
            elif not buf and not text.startswith("("):
                title = text
        elif s and not s.upper().startswith("USE "):
            buf.append(line)
            if s.split("--")[0].rstrip().endswith(";"):
                sql = "\n".join(buf).strip()
                sections.setdefault(section, []).append((title or "check the result", sql))
                buf, title = [], ""
    return sections


def reset_database():
    """Re-run main.sql: drops PharmacyDB and rebuilds it with the sample data."""
    script = (SQL_DIR / "main.sql").read_text(encoding="utf-8-sig")
    conn = connect(database=None)
    try:
        cur = conn.cursor()
        for statement in split_sql(script):
            cur.execute(statement)
        conn.commit()
    finally:
        conn.close()
