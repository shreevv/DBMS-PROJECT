import streamlit as st

from db_config import APP_SUBTITLE, APP_TITLE, DB_CONFIG
from db_utils import check_connection
from ui_components import apply_custom_css, page_header, show_error, show_success, show_warning


st.set_page_config(
    page_title="FlexFlow DBMS Project",
    page_icon="️",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_custom_css()

ok, message = check_connection()
with st.sidebar:
    st.title("FlexFlow")
    st.write("Project: FlexFlow")
    st.write("Database: flexflow_db")
    st.write(f"Host: {DB_CONFIG['host']}")
    st.write(f"Port: {DB_CONFIG['port']}")
    st.write(f"User: {DB_CONFIG['user']}")
    st.write("Password: configured")
    st.divider()
    if ok:
        show_success("Connection active")
    else:
        show_error("Connection failed")

page_header(APP_TITLE, APP_SUBTITLE)
show_warning("Run project.sql once in MySQL Workbench before using the app. The frontend does not create, drop, or recreate the database.")

if ok:
    show_success(message)
else:
    show_error(message)
    st.markdown(
        """
        **Fix steps**

        1. Open MySQL Workbench.
        2. Connect to final.
        3. Run project.sql.
        4. Confirm flexflow_db exists.
        5. Restart Streamlit.
        """
    )

cols = st.columns(4)
cols[0].metric("Backend", "MySQL")
cols[1].metric("Database", "flexflow_db")
cols[2].metric("Tables", "7")
cols[3].metric("Demo SQL Files", "2")

st.markdown(
    """
    FlexFlow is a DBMS-backed fitness, workout, and subscription management system.
    The app provides a polished interface for CRUD operations, dashboards, reports,
    SQL concept demonstrations, and safe database administration.

    `project.sql` is the backend creation file. It defines the database, tables,
    sample data, views, stored procedures, foreign keys, and indexes.

    `project_queries.sql` is used by the Reports, SQL Concepts, and Query File
    Explorer pages to demonstrate DML, DQL, joins, grouping, subqueries, functions,
    views, stored procedure calls, transactions, and indexing.
    """
)
