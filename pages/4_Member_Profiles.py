import plotly.express as px
import streamlit as st

from db_utils import call_procedure, execute_query, fetch_df, friendly_db_error, get_dropdown_options, safe_fetch_view
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_warning


st.set_page_config(page_title="Member Profiles", page_icon="️", layout="wide")
apply_custom_css()
page_header("Member Profiles", "Profiles, plan assignment, progress, and weight procedure")

tabs = st.tabs(["View Profiles", "Add Profile", "Update Profile", "Delete Profile", "Member Progress", "Weight Update Procedure"])
fallback = """
SELECT u.user_id, u.username, u.email, mp.height_cm, mp.weight_kg, mp.fitness_goal, wp.plan_name, wp.difficulty_level, wp.goal_type
FROM users u JOIN member_profile mp ON u.user_id = mp.user_id
LEFT JOIN workout_plans wp ON mp.plan_id = wp.plan_id
"""

with tabs[0]:
    df = safe_fetch_view("view_member_fitness_overview", fallback)
    goals = ["All"] + sorted(df["fitness_goal"].dropna().unique().tolist()) if not df.empty else ["All"]
    plans = ["All"] + sorted(df["plan_name"].dropna().unique().tolist()) if not df.empty and "plan_name" in df else ["All"]
    goal = st.selectbox("Fitness goal", goals)
    plan = st.selectbox("Plan", plans)
    if goal != "All":
        df = df[df["fitness_goal"] == goal]
    if plan != "All":
        df = df[df["plan_name"] == plan]
    show_dataframe("Member Fitness Overview", df)

with tabs[1]:
    user_labels, user_map = get_dropdown_options("""
        SELECT u.user_id, u.username FROM users u
        LEFT JOIN member_profile mp ON u.user_id = mp.user_id
        WHERE u.role_id = 1 AND mp.user_id IS NULL ORDER BY u.user_id
    """, "username", "user_id")
    plan_labels, plan_map = get_dropdown_options("SELECT plan_id, plan_name FROM workout_plans ORDER BY plan_id", "plan_name", "plan_id")
    with st.form("add_profile"):
        user_label = st.selectbox("Member user", user_labels) if user_labels else None
        height = st.number_input("Height cm", min_value=50.0, max_value=250.0, value=170.0)
        weight = st.number_input("Weight kg", min_value=20.0, max_value=250.0, value=70.0)
        goal = st.text_input("Fitness goal")
        plan_label = st.selectbox("Workout plan", plan_labels) if plan_labels else None
        submitted = st.form_submit_button("Add Profile")
    if submitted:
        if not user_label or not goal.strip() or not plan_label:
            show_error("Member, fitness goal, and plan are required.")
        else:
            try:
                execute_query("INSERT INTO member_profile (user_id, height_cm, weight_kg, fitness_goal, plan_id) VALUES (%s,%s,%s,%s,%s)", (user_map[user_label], height, weight, goal.strip(), plan_map[plan_label]))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception as exc:
                show_error(friendly_db_error(exc))

with tabs[2]:
    labels, mapping = get_dropdown_options("SELECT mp.user_id, u.username FROM member_profile mp JOIN users u ON mp.user_id=u.user_id ORDER BY mp.user_id", "username", "user_id")
    plan_labels, plan_map = get_dropdown_options("SELECT plan_id, plan_name FROM workout_plans ORDER BY plan_id", "plan_name", "plan_id")
    if labels:
        selected = st.selectbox("Member", labels)
        user_id = mapping[selected]
        current = fetch_df("SELECT * FROM member_profile WHERE user_id=%s", (user_id,))
        with st.form("update_profile"):
            height = st.number_input("Height cm", min_value=50.0, max_value=250.0, value=float(current.iloc[0]["height_cm"]))
            weight = st.number_input("Weight kg", min_value=20.0, max_value=250.0, value=float(current.iloc[0]["weight_kg"]))
            goal = st.text_input("Fitness goal", value=current.iloc[0]["fitness_goal"])
            plan_label = st.selectbox("Plan", plan_labels)
            submitted = st.form_submit_button("Update Profile")
        if submitted:
            try:
                execute_query("UPDATE member_profile SET height_cm=%s, weight_kg=%s, fitness_goal=%s, plan_id=%s WHERE user_id=%s", (height, weight, goal.strip(), plan_map[plan_label], user_id))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception as exc:
                show_error(friendly_db_error(exc))
    else:
        show_warning("No member profiles available.")

with tabs[3]:
    labels, mapping = get_dropdown_options("SELECT mp.user_id, u.username FROM member_profile mp JOIN users u ON mp.user_id=u.user_id ORDER BY mp.user_id", "username", "user_id")
    if labels:
        selected = st.selectbox("Profile to delete", labels)
        show_warning("Workout logs for this member may be deleted because of cascade rules.")
        if st.checkbox("Confirm profile deletion") and st.button("Delete Profile"):
            try:
                execute_query("DELETE FROM member_profile WHERE user_id=%s", (mapping[selected],))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception as exc:
                show_error(friendly_db_error(exc))

with tabs[4]:
    labels, mapping = get_dropdown_options("SELECT mp.user_id, u.username FROM member_profile mp JOIN users u ON mp.user_id=u.user_id ORDER BY mp.user_id", "username", "user_id")
    if labels:
        selected = st.selectbox("Select member", labels)
        user_id = mapping[selected]
        summary = fetch_df("""
            SELECT u.username, wp.plan_name, mp.height_cm, mp.weight_kg, mp.fitness_goal,
                   COUNT(wl.log_id) AS total_workouts, IFNULL(SUM(wl.sets),0) AS total_sets,
                   IFNULL(SUM(wl.reps),0) AS total_reps, IFNULL(MAX(wl.weight_used),0) AS max_weight_lifted,
                   IFNULL(SUM(wl.sets * wl.reps * wl.weight_used),0) AS total_volume,
                   MAX(wl.workout_date) AS latest_workout_date
            FROM member_profile mp JOIN users u ON mp.user_id=u.user_id
            LEFT JOIN workout_plans wp ON mp.plan_id=wp.plan_id
            LEFT JOIN workout_logs wl ON mp.user_id=wl.user_id
            WHERE mp.user_id=%s GROUP BY u.username, wp.plan_name, mp.height_cm, mp.weight_kg, mp.fitness_goal
        """, (user_id,))
        show_dataframe("Progress Summary", summary)
        logs = fetch_df("""
            SELECT wl.workout_date, e.muscle_group, COUNT(*) AS total_logs, SUM(wl.sets * wl.reps * wl.weight_used) AS volume
            FROM workout_logs wl JOIN exercises e ON wl.exercise_id=e.exercise_id
            WHERE wl.user_id=%s GROUP BY wl.workout_date, e.muscle_group ORDER BY wl.workout_date
        """, (user_id,))
        if not logs.empty:
            st.plotly_chart(px.bar(logs, x="workout_date", y="total_logs", title="Workouts Over Time"), use_container_width=True)
            st.plotly_chart(px.pie(logs, names="muscle_group", values="total_logs", title="Muscle Group Distribution"), use_container_width=True)

with tabs[5]:
    labels, mapping = get_dropdown_options("SELECT mp.user_id, u.username FROM member_profile mp JOIN users u ON mp.user_id=u.user_id ORDER BY mp.user_id", "username", "user_id")
    if labels:
        selected = st.selectbox("Member for weight update", labels)
        new_weight = st.number_input("New weight kg", min_value=20.0, max_value=250.0, value=70.0)
        if st.button("Run update_member_weight"):
            try:
                call_procedure("update_member_weight", [mapping[selected], new_weight])
            except Exception:
                execute_query("UPDATE member_profile SET weight_kg=%s WHERE user_id=%s", (new_weight, mapping[selected]))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()
