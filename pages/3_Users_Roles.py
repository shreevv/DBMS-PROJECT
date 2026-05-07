import plotly.express as px
import streamlit as st

from db_utils import execute_query, fetch_df, friendly_db_error, get_dropdown_options
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_warning


st.set_page_config(page_title="Users and Roles", page_icon="️", layout="wide")
apply_custom_css()
page_header("Users and Roles", "Live CRUD for users and role master data")

tabs = st.tabs(["View Users", "Add User", "Update User", "Delete User", "Roles Management", "User Role Report"])

users_sql = """
SELECT u.user_id, u.username, u.email, r.role_name, u.date_joined
FROM users u
JOIN roles r ON u.role_id = r.role_id
ORDER BY u.user_id
"""

with tabs[0]:
    df = fetch_df(users_sql)
    search = st.text_input("Search username or email")
    roles = ["All"] + sorted(df["role_name"].dropna().unique().tolist()) if not df.empty else ["All"]
    role_filter = st.selectbox("Role filter", roles)
    if search and not df.empty:
        df = df[df["username"].str.contains(search, case=False, na=False) | df["email"].str.contains(search, case=False, na=False)]
    if role_filter != "All" and not df.empty:
        df = df[df["role_name"] == role_filter]
    show_dataframe("Users", df)

with tabs[1]:
    role_labels, role_map = get_dropdown_options("SELECT role_id, role_name FROM roles ORDER BY role_id", "role_name", "role_id")
    with st.form("add_user"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        role_label = st.selectbox("Role", role_labels) if role_labels else None
        submitted = st.form_submit_button("Add User")
    if submitted:
        if not username.strip() or "@" not in email or not password or not role_label:
            show_error("Username, valid email, password, and role are required.")
        else:
            try:
                execute_query(
                    "INSERT INTO users (username, email, password_hash, role_id) VALUES (%s, %s, %s, %s)",
                    (username.strip(), email.strip(), "hashed_" + password, role_map[role_label]),
                )
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception as exc:
                show_error(friendly_db_error(exc))

with tabs[2]:
    labels, mapping = get_dropdown_options("SELECT user_id, username FROM users ORDER BY user_id", "username", "user_id")
    role_labels, role_map = get_dropdown_options("SELECT role_id, role_name FROM roles ORDER BY role_id", "role_name", "role_id")
    if labels:
        selected = st.selectbox("User", labels)
        user_id = mapping[selected]
        current = fetch_df("SELECT username, email, role_id FROM users WHERE user_id=%s", (user_id,))
        with st.form("update_user"):
            username = st.text_input("New username", value=current.iloc[0]["username"])
            email = st.text_input("New email", value=current.iloc[0]["email"])
            role_label = st.selectbox("New role", role_labels)
            submitted = st.form_submit_button("Update User")
        if submitted:
            if not username.strip() or "@" not in email:
                show_error("Username and valid email are required.")
            else:
                try:
                    execute_query("UPDATE users SET username=%s, email=%s, role_id=%s WHERE user_id=%s", (username.strip(), email.strip(), role_map[role_label], user_id))
                    st.cache_data.clear()
                    st.success("Saved to MySQL successfully.")
                    st.rerun()
                except Exception as exc:
                    show_error(friendly_db_error(exc))
    else:
        show_warning("No users available.")

with tabs[3]:
    labels, mapping = get_dropdown_options("SELECT user_id, username FROM users ORDER BY user_id", "username", "user_id")
    if labels:
        selected = st.selectbox("Delete user", labels)
        show_warning("Deleting a user may cascade to member profiles, workout logs, and subscriptions.")
        confirm = st.checkbox("I understand and want to delete this user")
        if st.button("Delete User") and confirm:
            try:
                execute_query("DELETE FROM users WHERE user_id=%s", (mapping[selected],))
                st.cache_data.clear()
                st.success("Saved to MySQL successfully.")
                st.rerun()
            except Exception as exc:
                show_error(friendly_db_error(exc))

with tabs[4]:
    show_dataframe("Roles", fetch_df("SELECT * FROM roles ORDER BY role_id"))
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.form("add_role"):
            role_name = st.text_input("Role name")
            if st.form_submit_button("Add Role"):
                if not role_name.strip():
                    show_error("Role name is required.")
                else:
                    try:
                        execute_query("INSERT INTO roles (role_name) VALUES (%s)", (role_name.strip(),))
                        st.cache_data.clear()
                        st.rerun()
                    except Exception as exc:
                        show_error(friendly_db_error(exc))
    role_labels, role_map = get_dropdown_options("SELECT role_id, role_name FROM roles ORDER BY role_id", "role_name", "role_id")
    with c2:
        if role_labels:
            old = st.selectbox("Role to update", role_labels)
            new_name = st.text_input("Updated role name")
            if st.button("Update Role") and new_name.strip():
                try:
                    execute_query("UPDATE roles SET role_name=%s WHERE role_id=%s", (new_name.strip(), role_map[old]))
                    st.cache_data.clear()
                    st.rerun()
                except Exception as exc:
                    show_error(friendly_db_error(exc))
    with c3:
        if role_labels:
            doomed = st.selectbox("Role to delete", role_labels)
            if st.button("Delete Role"):
                try:
                    execute_query("DELETE FROM roles WHERE role_id=%s", (role_map[doomed],))
                    st.cache_data.clear()
                    st.rerun()
                except Exception as exc:
                    show_error("Cannot delete this record because it is used in another table.")

with tabs[5]:
    report = fetch_df("""
        SELECT r.role_name, COUNT(u.user_id) AS total_users
        FROM roles r LEFT JOIN users u ON r.role_id = u.role_id
        GROUP BY r.role_name ORDER BY total_users DESC
    """)
    show_dataframe("Users by Role", report)
    if not report.empty:
        st.plotly_chart(px.bar(report, x="role_name", y="total_users"), use_container_width=True)
