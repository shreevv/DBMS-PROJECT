from pathlib import Path

import plotly.express as px
import streamlit as st

from db_utils import fetch_df, read_sql_file
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_sql_expander, show_success


st.set_page_config(page_title="Reports and Analytics", page_icon="️", layout="wide")
apply_custom_css()
page_header("Reports and Analytics", "Safe report outputs based on project_queries.sql")

query_path = Path.cwd() / "project_queries.sql"
sql_text = read_sql_file(query_path)
if sql_text.startswith("SQL file not found") or sql_text.startswith("Could not read"):
    show_error(sql_text)
else:
    show_success("project_queries.sql loaded successfully")


reports = [
    ("Basic Table Outputs", "SELECT * FROM users"),
    ("Member Fitness Overview", "SELECT * FROM view_member_fitness_overview"),
    ("Workout Log Details", "SELECT * FROM view_workout_log_details"),
    ("Active Subscriptions", "SELECT * FROM view_active_subscriptions"),
    ("Public Member Progress", "SELECT * FROM view_public_member_progress"),
    ("Revenue by Status", "SELECT status, COUNT(subscription_id) AS total_subscriptions, SUM(amount) AS total_amount FROM subscriptions GROUP BY status"),
    ("Member Workout Count", """
        SELECT u.username, COUNT(wl.log_id) AS total_workouts
        FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
        LEFT JOIN workout_logs wl ON mp.user_id = wl.user_id
        GROUP BY u.username ORDER BY total_workouts DESC
    """),
    ("Maximum Weight Lifted by Member", """
        SELECT u.username, MAX(wl.weight_used) AS max_weight_lifted
        FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
        JOIN workout_logs wl ON mp.user_id = wl.user_id
        GROUP BY u.username ORDER BY max_weight_lifted DESC
    """),
    ("Plan Wise Member Count", """
        SELECT wp.plan_name, COUNT(mp.user_id) AS total_members
        FROM workout_plans wp LEFT JOIN member_profile mp ON wp.plan_id = mp.plan_id
        GROUP BY wp.plan_name
    """),
    ("Exercise Usage Count", """
        SELECT e.exercise_name, e.muscle_group, COUNT(wl.log_id) AS times_logged
        FROM exercises e LEFT JOIN workout_logs wl ON e.exercise_id = wl.exercise_id
        GROUP BY e.exercise_name, e.muscle_group ORDER BY times_logged DESC
    """),
    ("Subscription Status Report", "SELECT status, COUNT(*) AS total_subscriptions, SUM(amount) AS total_amount FROM subscriptions GROUP BY status"),
    ("Full Member Profile Report", """
        SELECT u.user_id, u.username, u.email, mp.height_cm, mp.weight_kg, mp.fitness_goal,
               wp.plan_name, wp.difficulty_level, wp.goal_type,
               COUNT(wl.log_id) AS total_workouts, IFNULL(SUM(wl.sets * wl.reps * wl.weight_used),0) AS total_volume
        FROM users u JOIN member_profile mp ON u.user_id=mp.user_id
        LEFT JOIN workout_plans wp ON mp.plan_id=wp.plan_id
        LEFT JOIN workout_logs wl ON mp.user_id=wl.user_id
        GROUP BY u.user_id, u.username, u.email, mp.height_cm, mp.weight_kg, mp.fitness_goal, wp.plan_name, wp.difficulty_level, wp.goal_type
    """),
]

for title, query in reports:
    st.subheader(title)
    show_sql_expander(query, "SQL from project_queries.sql or matching report query")
    try:
        df = fetch_df(query)
        show_dataframe("Output", df)
        if not df.empty and len(df.columns) >= 2:
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            if numeric_cols:
                x_col = [c for c in df.columns if c not in numeric_cols][0] if any(c not in numeric_cols for c in df.columns) else df.columns[0]
                st.plotly_chart(px.bar(df, x=x_col, y=numeric_cols[0]), use_container_width=True)
    except Exception as exc:
        show_error(str(exc))
    st.divider()
