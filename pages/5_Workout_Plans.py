import plotly.express as px
import streamlit as st

from db_utils import execute_query, fetch_df, friendly_db_error, get_dropdown_options
from ui_components import apply_custom_css, page_header, show_dataframe, show_error


st.set_page_config(page_title="Workout Plans", page_icon="️", layout="wide")
apply_custom_css()
page_header("Workout Plans", "Plan catalog, assignment reporting, and goal mapping")

tabs = st.tabs(["View Plans", "Add Plan", "Update Plan", "Delete Plan", "Plan Usage Report", "Goal Mapping Report"])

with tabs[0]:
    show_dataframe("Workout Plans", fetch_df("SELECT * FROM workout_plans ORDER BY plan_id"))

with tabs[1]:
    with st.form("add_plan"):
        plan_name = st.text_input("Plan name")
        difficulty = st.text_input("Difficulty level")
        goal_type = st.text_input("Goal type")
        submitted = st.form_submit_button("Add Plan")
    if submitted:
        if not plan_name.strip():
            show_error("Plan name is required.")
        else:
            execute_query("INSERT INTO workout_plans (plan_name, difficulty_level, goal_type) VALUES (%s,%s,%s)", (plan_name.strip(), difficulty.strip(), goal_type.strip()))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[2]:
    labels, mapping = get_dropdown_options("SELECT plan_id, plan_name FROM workout_plans ORDER BY plan_id", "plan_name", "plan_id")
    if labels:
        selected = st.selectbox("Plan", labels)
        plan = fetch_df("SELECT * FROM workout_plans WHERE plan_id=%s", (mapping[selected],))
        with st.form("update_plan"):
            plan_name = st.text_input("Plan name", value=plan.iloc[0]["plan_name"])
            difficulty = st.text_input("Difficulty level", value=plan.iloc[0]["difficulty_level"])
            goal_type = st.text_input("Goal type", value=plan.iloc[0]["goal_type"])
            submitted = st.form_submit_button("Update Plan")
        if submitted:
            execute_query("UPDATE workout_plans SET plan_name=%s, difficulty_level=%s, goal_type=%s WHERE plan_id=%s", (plan_name.strip(), difficulty.strip(), goal_type.strip(), mapping[selected]))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[3]:
    labels, mapping = get_dropdown_options("SELECT plan_id, plan_name FROM workout_plans ORDER BY plan_id", "plan_name", "plan_id")
    if labels:
        selected = st.selectbox("Delete plan", labels)
        if st.checkbox("Confirm plan deletion") and st.button("Delete Plan"):
            try:
                execute_query("DELETE FROM workout_plans WHERE plan_id=%s", (mapping[selected],))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception as exc:
                show_error(friendly_db_error(exc))

usage_sql = """
SELECT wp.plan_name, COUNT(mp.user_id) AS total_members
FROM workout_plans wp
LEFT JOIN member_profile mp ON wp.plan_id = mp.plan_id
GROUP BY wp.plan_name
ORDER BY total_members DESC
"""
with tabs[4]:
    df = fetch_df(usage_sql)
    show_dataframe("Plan Usage", df)
    if not df.empty:
        st.plotly_chart(px.bar(df, x="plan_name", y="total_members"), use_container_width=True)

with tabs[5]:
    show_dataframe("Goal Mapping", fetch_df("""
        SELECT u.username AS member_name, mp.fitness_goal, wp.plan_name, wp.difficulty_level
        FROM member_profile mp JOIN users u ON mp.user_id=u.user_id
        LEFT JOIN workout_plans wp ON mp.plan_id=wp.plan_id
        ORDER BY u.username
    """))
