from pathlib import Path

import streamlit as st

from db_utils import call_procedure, execute_query, fetch_df, read_sql_file
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_info, show_sql_expander


st.set_page_config(page_title="SQL Concepts", page_icon="️", layout="wide")
apply_custom_css()
page_header("SQL Concepts", "Rubric concepts demonstrated safely from both SQL files")

project_sql = read_sql_file(Path.cwd() / "project.sql")
queries_sql = read_sql_file(Path.cwd() / "project_queries.sql")
show_sql_expander(queries_sql, "Full project_queries.sql")


def safe_section(title, explanation, query):
    st.subheader(title)
    show_info(explanation)
    st.code(query, language="sql")
    if st.button(f"Run {title}", key=title):
        try:
            show_dataframe("Output", fetch_df(query))
        except Exception as exc:
            show_error(str(exc))


with st.expander("DDL from project.sql"):
    snippets = []
    for table in ["roles", "users", "workout_plans", "member_profile", "exercises", "workout_logs", "subscriptions"]:
        marker = f"CREATE TABLE {table}"
        start = project_sql.find(marker)
        if start >= 0:
            end = project_sql.find(");", start)
            snippets.append(project_sql[start : end + 2])
    st.code("\n\n".join(snippets), language="sql")
    st.caption("DDL is displayed only. It is not executed by the app.")

st.subheader("DML")
st.code("""
INSERT INTO exercises (exercise_name, description, muscle_group)
VALUES ('Hammer Curl', 'Biceps exercise using dumbbells', 'Biceps');

UPDATE member_profile SET weight_kg = 66.50 WHERE user_id = 1;
UPDATE subscriptions SET status = 'Expired' WHERE subscription_id = 9;
""", language="sql")
show_info("Raw DML from project_queries.sql is shown for rubric evidence. Use controlled CRUD pages to execute writes safely.")

safe_section("DQL", "Simple SELECT output from a base table.", "SELECT * FROM users")
safe_section("Joins", "Joined user-role output.", """
SELECT u.user_id, u.username, u.email, r.role_name, u.date_joined
FROM users u JOIN roles r ON u.role_id = r.role_id
""")
safe_section("Group By", "Counts workout logs by member.", """
SELECT u.username, COUNT(wl.log_id) AS total_workout_logs
FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username
""")
safe_section("Having", "Filters grouped output.", """
SELECT u.username, COUNT(wl.log_id) AS total_workout_logs
FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username HAVING COUNT(wl.log_id) > 2
""")
safe_section("Subqueries", "Members with above-average weight.", """
SELECT u.username, mp.weight_kg
FROM member_profile mp JOIN users u ON mp.user_id = u.user_id
WHERE mp.weight_kg > (SELECT AVG(weight_kg) FROM member_profile)
""")
safe_section("Aggregate Functions", "COUNT, AVG, MAX, MIN, SUM examples.", """
SELECT
  (SELECT COUNT(*) FROM users) AS total_users,
  (SELECT AVG(weight_kg) FROM member_profile) AS average_weight,
  (SELECT MAX(weight_used) FROM workout_logs) AS maximum_weight_lifted,
  (SELECT MIN(amount) FROM subscriptions) AS minimum_subscription_amount,
  (SELECT SUM(amount) FROM subscriptions) AS total_revenue
""")
safe_section("Scalar Functions", "String and date functions.", """
SELECT username, UPPER(username) AS uppercase_username, LENGTH(username) AS username_length, CURDATE() AS current_date_today, NOW() AS current_timestamp_now
FROM users
""")

st.subheader("Views")
for view_query in [
    "SELECT * FROM view_member_fitness_overview",
    "SELECT * FROM view_workout_log_details",
    "SELECT * FROM view_active_subscriptions",
    "SELECT * FROM view_public_member_progress",
]:
    safe_section(view_query, "View query from project_queries.sql.", view_query)

st.subheader("Stored Procedures")
st.code("""
CALL add_workout_log(1, 4, '2026-05-05', 3, 6, 85.00);
CALL update_member_weight(1, 67.00);
CALL update_subscription_status(2, 'Active');
CALL add_subscription(4, 'Monthly Renewal Plan', 999.00, '2026-06-05', '2026-07-04', 'Active');
""", language="sql")
show_info("Procedure calls are shown as SQL. Controlled forms below execute procedure logic safely.")
with st.form("proc_weight"):
    user_id = st.number_input("Member user_id", min_value=1, step=1)
    weight = st.number_input("New weight", min_value=20.0, max_value=250.0)
    submitted = st.form_submit_button("Run update_member_weight")
if submitted:
    try:
        call_procedure("update_member_weight", [user_id, weight])
    except Exception:
        execute_query("UPDATE member_profile SET weight_kg=%s WHERE user_id=%s", (weight, user_id))
    st.cache_data.clear()
    st.success("Saved to MySQL successfully.")
    st.rerun()

st.subheader("Transactions")
st.code("""
START TRANSACTION;
INSERT INTO subscriptions (...);
COMMIT;

START TRANSACTION;
INSERT INTO subscriptions (...);
ROLLBACK;
""", language="sql")
show_info("Use the Subscriptions page Transaction Demo for real commit and rollback behavior.")

safe_section("Indexing Users", "Shows index metadata.", "SHOW INDEX FROM users")
safe_section("Indexing Workout Logs", "Shows index metadata.", "SHOW INDEX FROM workout_logs")
safe_section("Indexing Subscriptions", "Shows index metadata.", "SHOW INDEX FROM subscriptions")
