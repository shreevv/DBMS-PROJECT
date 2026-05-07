import streamlit as st

from db_config import DB_CONFIG
from db_utils import check_connection, fetch_df
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_success


st.set_page_config(page_title="Database Admin", page_icon="️", layout="wide")
apply_custom_css()
page_header("Database Admin", "Safe read-only MySQL metadata")

ok, message = check_connection()
if ok:
    show_success(message)
else:
    show_error(message)

show_dataframe("Tables", fetch_df("SHOW TABLES"))
counts = []
for table in ["roles", "users", "workout_plans", "member_profile", "exercises", "workout_logs", "subscriptions"]:
    try:
        df = fetch_df(f"SELECT COUNT(*) AS row_count FROM {table}")
        counts.append({"table_name": table, "row_count": int(df.iloc[0]["row_count"])})
    except Exception:
        counts.append({"table_name": table, "row_count": None})
show_dataframe("Row Count of Each Table", __import__("pandas").DataFrame(counts))
show_dataframe("Views List", fetch_df("SHOW FULL TABLES WHERE Table_type = 'VIEW'"))
show_dataframe("Stored Procedures", fetch_df("SHOW PROCEDURE STATUS WHERE Db = 'flexflow_db'"))
show_dataframe("Indexes - users", fetch_df("SHOW INDEX FROM users"))
show_dataframe("Indexes - workout_logs", fetch_df("SHOW INDEX FROM workout_logs"))
show_dataframe("Indexes - subscriptions", fetch_df("SHOW INDEX FROM subscriptions"))
show_dataframe("Foreign Keys", fetch_df("""
SELECT TABLE_NAME, COLUMN_NAME, CONSTRAINT_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'flexflow_db' AND REFERENCED_TABLE_NAME IS NOT NULL
"""))
show_dataframe("Database Size", fetch_df("""
SELECT table_schema AS database_name,
       ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS size_mb
FROM information_schema.tables
WHERE table_schema = 'flexflow_db'
GROUP BY table_schema
"""))
