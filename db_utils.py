import re
from pathlib import Path

import mysql.connector
import pandas as pd
from mysql.connector import Error

from db_config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def check_connection():
    conn = None
    try:
        conn = get_connection()
        if conn.is_connected():
            return True, "Connected to MySQL flexflow_db successfully."
        return False, "Could not connect to MySQL."
    except Error as exc:
        return False, f"Could not connect to MySQL. Check Workbench connection, password 10425, and flexflow_db. Details: {exc}"
    finally:
        if conn and conn.is_connected():
            conn.close()


def fetch_df(query, params=None):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        rows = cursor.fetchall()
        return pd.DataFrame(rows)
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def execute_query(query, params=None):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return cursor.rowcount
    except Error:
        if conn:
            conn.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def call_procedure(proc_name, args=None):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.callproc(proc_name, args or [])
        conn.commit()
        return True
    except Error:
        if conn:
            conn.rollback()
        raise
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def execute_transaction(queries_with_params):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        conn.start_transaction()
        cursor = conn.cursor()
        for query, params in queries_with_params:
            cursor.execute(query, params or ())
        conn.commit()
        return True, "Transaction committed successfully."
    except Error as exc:
        if conn:
            conn.rollback()
        return False, f"Transaction rolled back. Details: {exc}"
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def safe_fetch_view(view_name, fallback_query):
    try:
        return fetch_df(f"SELECT * FROM {view_name}")
    except Error:
        return fetch_df(fallback_query)


def get_dropdown_options(query, label_col, id_col):
    df = fetch_df(query)
    if df.empty:
        return [], {}
    labels = []
    mapping = {}
    for _, row in df.iterrows():
        label = f"{row[label_col]} (ID: {row[id_col]})"
        labels.append(label)
        mapping[label] = int(row[id_col])
    return labels, mapping


def read_sql_file(file_path):
    try:
        return Path(file_path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return Path(file_path).read_text(encoding="latin-1")
    except FileNotFoundError:
        return f"SQL file not found: {file_path}"
    except OSError as exc:
        return f"Could not read SQL file: {exc}"


def _strip_line_comments(sql_text):
    lines = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or stripped.upper().startswith("USE "):
            continue
        lines.append(line)
    return "\n".join(lines)


def split_sql_statements(sql_text):
    text = _strip_line_comments(sql_text)
    statements = []
    current = []
    in_single = False
    in_double = False
    for char in text:
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        if char == ";" and not in_single and not in_double:
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
        else:
            current.append(char)
    tail = "".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def classify_query(query):
    cleaned = re.sub(r"\s+", " ", query.strip()).upper()
    if not cleaned:
        return "UNKNOWN"
    first = cleaned.split(" ", 1)[0]
    if first in {"SELECT", "SHOW", "INSERT", "UPDATE", "DELETE", "CALL"}:
        return first
    if first in {"START", "COMMIT", "ROLLBACK"}:
        return "TRANSACTION"
    if first in {"CREATE", "ALTER", "DROP", "TRUNCATE", "USE", "DELIMITER"}:
        return "DDL"
    return "UNKNOWN"


def is_safe_read_query(query):
    cleaned = query.strip().upper()
    return cleaned.startswith("SELECT") or cleaned.startswith("SHOW")


def run_safe_query_from_file(query):
    if not is_safe_read_query(query):
        raise ValueError("This query modifies data, so use the controlled CRUD pages instead.")
    return fetch_df(query)


def friendly_db_error(exc):
    msg = str(exc)
    lower = msg.lower()
    if "duplicate" in lower and "email" in lower:
        return "Email already exists. Please use another email."
    if "duplicate" in lower:
        return "Duplicate value already exists. Please use another value."
    if "foreign key constraint fails" in lower or "1451" in lower:
        return "Cannot delete this record because it is used in another table."
    if "procedure" in lower and ("does not exist" in lower or "1305" in lower):
        return "Procedure not found. Using direct SQL fallback."
    if "view" in lower:
        return "View not found. Using fallback query."
    return msg
