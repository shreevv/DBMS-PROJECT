from pathlib import Path

import pandas as pd
import streamlit as st

from db_utils import classify_query, is_safe_read_query, read_sql_file, run_safe_query_from_file, split_sql_statements
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_info, show_sql_expander


st.set_page_config(page_title="Query File Explorer", page_icon="️", layout="wide")
apply_custom_css()
page_header("Query File Explorer", "Reads project.sql and project_queries.sql without rewriting them")

tabs = st.tabs(["project.sql", "project_queries.sql"])

with tabs[0]:
    sql_text = read_sql_file(Path.cwd() / "project.sql")
    show_info("project.sql is the backend setup file. It is displayed and parsed, not executed.")
    show_sql_expander(sql_text, "Full project.sql")
    tables = []
    views = []
    procedures = []
    for line in sql_text.splitlines():
        clean = line.strip()
        upper = clean.upper()
        if upper.startswith("CREATE TABLE"):
            tables.append(clean.split()[2])
        elif upper.startswith("CREATE VIEW"):
            views.append(clean.split()[2])
        elif upper.startswith("CREATE PROCEDURE"):
            procedures.append(clean.split("(")[0].split()[-1])
    show_dataframe("Extracted Tables", pd.DataFrame({"table_name": tables}))
    show_dataframe("Extracted Views", pd.DataFrame({"view_name": views}))
    show_dataframe("Extracted Stored Procedures", pd.DataFrame({"procedure_name": procedures}))

with tabs[1]:
    sql_text = read_sql_file(Path.cwd() / "project_queries.sql")
    show_sql_expander(sql_text, "Full project_queries.sql")
    statements = split_sql_statements(sql_text)
    classified = pd.DataFrame(
        [{"number": i + 1, "type": classify_query(stmt), "safe_to_run": is_safe_read_query(stmt), "statement": stmt} for i, stmt in enumerate(statements)]
    )
    show_dataframe("Classified Statements", classified)
    if statements:
        choice = st.selectbox("Statement number", classified["number"].tolist())
        selected = statements[int(choice) - 1]
        st.code(selected, language="sql")
        if is_safe_read_query(selected):
            if st.button("Run Selected SELECT/SHOW"):
                try:
                    show_dataframe("Query Output", run_safe_query_from_file(selected))
                except Exception as exc:
                    show_error(str(exc))
        else:
            show_error("This query modifies data, so use the controlled CRUD pages instead.")
