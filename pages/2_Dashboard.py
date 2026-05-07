import plotly.express as px
import streamlit as st

from db_utils import fetch_df
from ui_components import apply_custom_css, page_header, show_dataframe, show_error


st.set_page_config(page_title="FlexFlow Dashboard", page_icon="️", layout="wide")
apply_custom_css()
page_header("Dashboard", "Live operational metrics from MySQL")

if st.button("Refresh"):
    st.cache_data.clear()
    st.rerun()


def scalar(query, default=0):
    try:
        df = fetch_df(query)
        if df.empty:
            return default
        return df.iloc[0, 0] if df.iloc[0, 0] is not None else default
    except Exception as exc:
        show_error(str(exc))
        return default


metrics = [
    ("Total Users", "SELECT COUNT(*) FROM users"),
    ("Total Members", "SELECT COUNT(*) FROM users WHERE role_id = 1"),
    ("Total Trainers", "SELECT COUNT(*) FROM users WHERE role_id = 2"),
    ("Total Admins", "SELECT COUNT(*) FROM users WHERE role_id = 3"),
    ("Workout Plans", "SELECT COUNT(*) FROM workout_plans"),
    ("Exercises", "SELECT COUNT(*) FROM exercises"),
    ("Workout Logs", "SELECT COUNT(*) FROM workout_logs"),
    ("Active Subscriptions", "SELECT COUNT(*) FROM subscriptions WHERE status = 'Active'"),
    ("Pending Subscriptions", "SELECT COUNT(*) FROM subscriptions WHERE status = 'Pending'"),
    ("Expired Subscriptions", "SELECT COUNT(*) FROM subscriptions WHERE status = 'Expired'"),
    ("Total Revenue", "SELECT IFNULL(SUM(amount),0) FROM subscriptions"),
    ("Average Member Weight", "SELECT IFNULL(ROUND(AVG(weight_kg),2),0) FROM member_profile"),
    ("Maximum Weight Lifted", "SELECT IFNULL(MAX(weight_used),0) FROM workout_logs"),
]

for start in range(0, len(metrics), 4):
    cols = st.columns(4)
    for col, (label, query) in zip(cols, metrics[start : start + 4]):
        col.metric(label, scalar(query))

st.divider()
charts = st.columns(2)
status_df = fetch_df("SELECT status, COUNT(*) AS total FROM subscriptions GROUP BY status")
if not status_df.empty:
    charts[0].plotly_chart(px.pie(status_df, names="status", values="total", title="Subscription Status"), use_container_width=True)
member_logs = fetch_df("""
    SELECT u.username, COUNT(wl.log_id) AS total_logs
    FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
    LEFT JOIN workout_logs wl ON mp.user_id = wl.user_id
    GROUP BY u.username ORDER BY total_logs DESC
""")
if not member_logs.empty:
    charts[1].plotly_chart(px.bar(member_logs, x="username", y="total_logs", title="Workout Logs by Member"), use_container_width=True)

charts = st.columns(2)
muscle_df = fetch_df("""
    SELECT e.muscle_group, COUNT(wl.log_id) AS total_logs
    FROM exercises e LEFT JOIN workout_logs wl ON e.exercise_id = wl.exercise_id
    GROUP BY e.muscle_group ORDER BY total_logs DESC
""")
if not muscle_df.empty:
    charts[0].plotly_chart(px.bar(muscle_df, x="muscle_group", y="total_logs", title="Muscle Group Usage"), use_container_width=True)
revenue_df = fetch_df("SELECT status, IFNULL(SUM(amount),0) AS revenue FROM subscriptions GROUP BY status")
if not revenue_df.empty:
    charts[1].plotly_chart(px.bar(revenue_df, x="status", y="revenue", title="Revenue by Subscription Status"), use_container_width=True)

plan_df = fetch_df("""
    SELECT wp.plan_name, COUNT(mp.user_id) AS total_members
    FROM workout_plans wp LEFT JOIN member_profile mp ON wp.plan_id = mp.plan_id
    GROUP BY wp.plan_name ORDER BY total_members DESC
""")
if not plan_df.empty:
    st.plotly_chart(px.bar(plan_df, x="plan_name", y="total_members", title="Workout Plan Member Count"), use_container_width=True)

tables = st.columns(2)
with tables[0]:
    show_dataframe("Latest 10 Workout Logs", fetch_df("SELECT * FROM view_workout_log_details ORDER BY workout_date DESC, log_id DESC LIMIT 10"))
    show_dataframe("Top 5 Active Members", fetch_df("""
        SELECT u.username, COUNT(wl.log_id) AS total_workouts
        FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
        LEFT JOIN workout_logs wl ON mp.user_id = wl.user_id
        GROUP BY u.username ORDER BY total_workouts DESC LIMIT 5
    """))
with tables[1]:
    show_dataframe("Latest 10 Subscriptions", fetch_df("""
        SELECT s.subscription_id, u.username, s.subscription_name, s.amount, s.payment_date, s.start_date, s.expiry_date, s.status
        FROM subscriptions s JOIN users u ON s.user_id = u.user_id
        ORDER BY s.payment_date DESC LIMIT 10
    """))
    show_dataframe("Top 5 Used Exercises", fetch_df("""
        SELECT e.exercise_name, e.muscle_group, COUNT(wl.log_id) AS times_logged
        FROM exercises e LEFT JOIN workout_logs wl ON e.exercise_id = wl.exercise_id
        GROUP BY e.exercise_name, e.muscle_group ORDER BY times_logged DESC LIMIT 5
    """))
