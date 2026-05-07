import plotly.express as px
import streamlit as st

from db_utils import execute_query, fetch_df, friendly_db_error, get_dropdown_options, safe_fetch_view
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_info


st.set_page_config(page_title="Exercises", page_icon="️", layout="wide")
apply_custom_css()
page_header("Exercises", "Exercise master data and normalization demonstration")

tabs = st.tabs(["Exercise Library", "Add Exercise", "Update Exercise", "Delete Exercise", "Exercise Usage Report", "Redundancy Demonstration"])

with tabs[0]:
    df = fetch_df("SELECT * FROM exercises ORDER BY exercise_id")
    search = st.text_input("Search exercise name")
    groups = ["All"] + sorted(df["muscle_group"].dropna().unique().tolist()) if not df.empty else ["All"]
    group = st.selectbox("Muscle group", groups)
    if search and not df.empty:
        df = df[df["exercise_name"].str.contains(search, case=False, na=False)]
    if group != "All":
        df = df[df["muscle_group"] == group]
    show_dataframe("Exercise Library", df)

with tabs[1]:
    with st.form("add_exercise"):
        name = st.text_input("Exercise name")
        description = st.text_area("Description")
        muscle = st.text_input("Muscle group")
        submitted = st.form_submit_button("Add Exercise")
    if submitted:
        if not name.strip() or not muscle.strip():
            show_error("Exercise name and muscle group are required.")
        else:
            execute_query("INSERT INTO exercises (exercise_name, description, muscle_group) VALUES (%s,%s,%s)", (name.strip(), description.strip(), muscle.strip()))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[2]:
    labels, mapping = get_dropdown_options("SELECT exercise_id, exercise_name FROM exercises ORDER BY exercise_id", "exercise_name", "exercise_id")
    if labels:
        selected = st.selectbox("Exercise", labels)
        current = fetch_df("SELECT * FROM exercises WHERE exercise_id=%s", (mapping[selected],))
        with st.form("update_exercise"):
            name = st.text_input("Exercise name", value=current.iloc[0]["exercise_name"])
            description = st.text_area("Description", value=current.iloc[0]["description"] or "")
            muscle = st.text_input("Muscle group", value=current.iloc[0]["muscle_group"])
            submitted = st.form_submit_button("Update Exercise")
        if submitted:
            if not name.strip() or not muscle.strip():
                show_error("Exercise name and muscle group are required.")
            else:
                execute_query("UPDATE exercises SET exercise_name=%s, description=%s, muscle_group=%s WHERE exercise_id=%s", (name.strip(), description.strip(), muscle.strip(), mapping[selected]))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()

with tabs[3]:
    labels, mapping = get_dropdown_options("SELECT exercise_id, exercise_name FROM exercises ORDER BY exercise_id", "exercise_name", "exercise_id")
    if labels:
        selected = st.selectbox("Delete exercise", labels)
        if st.checkbox("Confirm exercise deletion") and st.button("Delete Exercise"):
            try:
                execute_query("DELETE FROM exercises WHERE exercise_id=%s", (mapping[selected],))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception:
                show_error("Cannot delete this exercise because it is used in workout logs.")

usage_sql = """
SELECT e.exercise_name, e.muscle_group, COUNT(wl.log_id) AS times_logged,
       IFNULL(MAX(wl.weight_used),0) AS max_weight_used,
       IFNULL(AVG(wl.weight_used),0) AS avg_weight_used
FROM exercises e
LEFT JOIN workout_logs wl ON e.exercise_id = wl.exercise_id
GROUP BY e.exercise_name, e.muscle_group
ORDER BY times_logged DESC
"""
with tabs[4]:
    usage = fetch_df(usage_sql)
    show_dataframe("Exercise Usage", usage)
    if not usage.empty:
        st.plotly_chart(px.bar(usage, x="exercise_name", y="times_logged", color="muscle_group"), use_container_width=True)

with tabs[5]:
    show_info("exercises stores exercise details once. workout_logs stores only exercise_id, avoiding repeated exercise descriptions in every log.")
    c1, c2 = st.columns(2)
    with c1:
        show_dataframe("exercises table", fetch_df("SELECT * FROM exercises ORDER BY exercise_id"))
    with c2:
        show_dataframe("workout_logs table", fetch_df("SELECT * FROM workout_logs ORDER BY log_id"))
    show_dataframe("Joined Output", safe_fetch_view("view_workout_log_details", """
        SELECT wl.log_id, u.username, e.exercise_name, e.muscle_group, wl.workout_date, wl.sets, wl.reps, wl.weight_used
        FROM workout_logs wl JOIN users u ON wl.user_id=u.user_id JOIN exercises e ON wl.exercise_id=e.exercise_id
    """))
