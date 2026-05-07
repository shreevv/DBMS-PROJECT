import plotly.express as px
import streamlit as st

from db_utils import call_procedure, execute_query, fetch_df, friendly_db_error, get_dropdown_options, safe_fetch_view
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_warning


st.set_page_config(page_title="Workout Logs", page_icon="️", layout="wide")
apply_custom_css()
page_header("Workout Logs", "Workout history, CRUD, filtering, and analytics")

tabs = st.tabs(["Full Workout History", "Add Workout Log", "Update Workout Log", "Delete Workout Log", "Filter Workout Logs", "Workout Analytics", "Member Comparison"])
fallback = """
SELECT wl.log_id, u.username, e.exercise_name, e.muscle_group, wl.workout_date, wl.sets, wl.reps, wl.weight_used
FROM workout_logs wl JOIN users u ON wl.user_id=u.user_id JOIN exercises e ON wl.exercise_id=e.exercise_id
"""

with tabs[0]:
    show_dataframe("Full Workout History", safe_fetch_view("view_workout_log_details", fallback + " ORDER BY wl.workout_date DESC"))

member_labels, member_map = get_dropdown_options("SELECT mp.user_id, u.username FROM member_profile mp JOIN users u ON mp.user_id=u.user_id ORDER BY u.username", "username", "user_id")
exercise_labels, exercise_map = get_dropdown_options("SELECT exercise_id, exercise_name FROM exercises ORDER BY exercise_name", "exercise_name", "exercise_id")

with tabs[1]:
    with st.form("add_log"):
        member = st.selectbox("Member", member_labels) if member_labels else None
        exercise = st.selectbox("Exercise", exercise_labels) if exercise_labels else None
        workout_date = st.date_input("Workout date")
        sets = st.number_input("Sets", min_value=1, step=1)
        reps = st.number_input("Reps", min_value=1, step=1)
        weight = st.number_input("Weight used", min_value=0.0, step=0.5)
        submitted = st.form_submit_button("Add Workout Log")
    if submitted:
        if not member or not exercise:
            show_error("Member and exercise are required.")
        else:
            try:
                call_procedure("add_workout_log", [member_map[member], exercise_map[exercise], workout_date, sets, reps, weight])
            except Exception:
                execute_query("INSERT INTO workout_logs (user_id, exercise_id, workout_date, sets, reps, weight_used) VALUES (%s,%s,%s,%s,%s,%s)", (member_map[member], exercise_map[exercise], workout_date, sets, reps, weight))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[2]:
    log_labels, log_map = get_dropdown_options("SELECT log_id, CONCAT('Log ', log_id) AS label FROM workout_logs ORDER BY log_id DESC", "label", "log_id")
    if log_labels:
        selected = st.selectbox("Log", log_labels)
        log = fetch_df("SELECT * FROM workout_logs WHERE log_id=%s", (log_map[selected],))
        with st.form("update_log"):
            exercise = st.selectbox("Exercise", exercise_labels)
            workout_date = st.date_input("Workout date", value=log.iloc[0]["workout_date"])
            sets = st.number_input("Sets", min_value=1, value=int(log.iloc[0]["sets"]))
            reps = st.number_input("Reps", min_value=1, value=int(log.iloc[0]["reps"]))
            weight = st.number_input("Weight used", min_value=0.0, value=float(log.iloc[0]["weight_used"]))
            submitted = st.form_submit_button("Update Workout Log")
        if submitted:
            execute_query("UPDATE workout_logs SET exercise_id=%s, workout_date=%s, sets=%s, reps=%s, weight_used=%s WHERE log_id=%s", (exercise_map[exercise], workout_date, sets, reps, weight, log_map[selected]))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[3]:
    log_labels, log_map = get_dropdown_options("SELECT log_id, CONCAT('Log ', log_id) AS label FROM workout_logs ORDER BY log_id DESC", "label", "log_id")
    if log_labels:
        selected = st.selectbox("Delete log", log_labels)
        if st.checkbox("Confirm log deletion") and st.button("Delete Workout Log"):
            execute_query("DELETE FROM workout_logs WHERE log_id=%s", (log_map[selected],))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[4]:
    df = fetch_df(fallback)
    member = st.selectbox("Member filter", ["All"] + sorted(df["username"].unique().tolist())) if not df.empty else "All"
    exercise = st.selectbox("Exercise filter", ["All"] + sorted(df["exercise_name"].unique().tolist())) if not df.empty else "All"
    muscle = st.selectbox("Muscle group filter", ["All"] + sorted(df["muscle_group"].unique().tolist())) if not df.empty else "All"
    date_range = st.date_input("Date range", value=())
    if member != "All":
        df = df[df["username"] == member]
    if exercise != "All":
        df = df[df["exercise_name"] == exercise]
    if muscle != "All":
        df = df[df["muscle_group"] == muscle]
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = date_range
        df = df[(df["workout_date"] >= start) & (df["workout_date"] <= end)]
    show_dataframe("Filtered Workout Logs", df)

with tabs[5]:
    analytics = fetch_df("""
        SELECT COUNT(*) AS total_logs, IFNULL(SUM(sets * reps * weight_used),0) AS total_volume,
               IFNULL(MAX(weight_used),0) AS max_weight, IFNULL(AVG(weight_used),0) AS average_weight,
               IFNULL(SUM(sets),0) AS total_sets, IFNULL(SUM(reps),0) AS total_reps,
               COUNT(DISTINCT exercise_id) AS unique_exercises
        FROM workout_logs
    """)
    show_dataframe("Workout Analytics", analytics)
    charts = fetch_df("""
        SELECT wl.workout_date, e.muscle_group, e.exercise_name, COUNT(*) AS total_logs,
               SUM(wl.sets * wl.reps * wl.weight_used) AS volume
        FROM workout_logs wl JOIN exercises e ON wl.exercise_id=e.exercise_id
        GROUP BY wl.workout_date, e.muscle_group, e.exercise_name
    """)
    if not charts.empty:
        st.plotly_chart(px.line(charts, x="workout_date", y="total_logs", title="Workouts Over Time"), use_container_width=True)
        st.plotly_chart(px.bar(charts, x="workout_date", y="volume", title="Volume Over Time"), use_container_width=True)
        st.plotly_chart(px.bar(charts, x="muscle_group", y="total_logs", title="Muscle Group Frequency"), use_container_width=True)
        st.plotly_chart(px.bar(charts, x="exercise_name", y="total_logs", title="Top Exercises"), use_container_width=True)

with tabs[6]:
    comparison = fetch_df("""
        SELECT u.username, COUNT(wl.log_id) AS total_logs, IFNULL(SUM(wl.sets * wl.reps * wl.weight_used),0) AS total_volume,
               IFNULL(MAX(wl.weight_used),0) AS max_weight
        FROM users u JOIN member_profile mp ON u.user_id=mp.user_id
        LEFT JOIN workout_logs wl ON mp.user_id=wl.user_id
        GROUP BY u.username ORDER BY total_volume DESC
    """)
    show_dataframe("Member Comparison", comparison)
    if not comparison.empty:
        st.plotly_chart(px.bar(comparison, x="username", y="total_volume"), use_container_width=True)
