import streamlit as st

from ui_components import apply_custom_css, page_header


st.set_page_config(page_title="FlexFlow Home", page_icon="️", layout="wide")
apply_custom_css()
page_header("FlexFlow", "Fitness, Workout and Subscription Management System")

st.markdown(
    """
    FlexFlow solves the management problem of a fitness center that needs one consistent
    system for members, trainers, administrators, workout plans, exercise logs, and paid
    subscriptions. The frontend is built for live MySQL operations, presentation, and DBMS
    evaluation.

    **Backend Architecture**

    `project.sql` creates `flexflow_db`, all tables, primary keys, foreign keys, sample
    data, views, stored procedures, and indexes. The app never modifies or executes this
    file automatically.

    **Frontend Purpose**

    The Streamlit frontend provides controlled CRUD screens, live dashboards, safe reports,
    SQL concept demonstrations, query-file exploration, and database metadata views.

    **How Both SQL Files Are Used**

    `project.sql` is treated as the source of the backend schema and setup. `project_queries.sql`
    is read by the Reports, SQL Concepts, and Query File Explorer pages to demonstrate rubric
    queries safely.
    """
)

tables = [
    ("roles", "Stores Member, Trainer, and Admin role records."),
    ("users", "Stores login identity and role assignment."),
    ("workout_plans", "Stores reusable plan definitions."),
    ("member_profile", "Stores fitness profile details for member users."),
    ("exercises", "Stores exercise master data once."),
    ("workout_logs", "Stores member exercise activity using foreign keys."),
    ("subscriptions", "Stores payment and subscription status records."),
]
st.subheader("Tables Summary")
st.table({"Table": [t[0] for t in tables], "Purpose": [t[1] for t in tables]})

st.subheader("Relationship Summary")
st.table(
    {
        "Relationship": [
            "roles 1:N users",
            "users 1:1 member_profile",
            "workout_plans 1:N member_profile",
            "member_profile 1:N workout_logs",
            "exercises 1:N workout_logs",
            "users 1:N subscriptions",
        ]
    }
)

st.subheader("DBMS Concepts Covered")
st.write(
    "DDL, DML, DQL, Joins, Group By, Having, Subqueries, Functions, Views, "
    "Stored Procedures, Transactions, Indexing, Primary Keys, and Foreign Keys."
)
