import plotly.express as px
import streamlit as st

from db_utils import call_procedure, execute_query, fetch_df, get_connection, get_dropdown_options, safe_fetch_view
from ui_components import apply_custom_css, page_header, show_dataframe, show_error, show_warning


st.set_page_config(page_title="Subscriptions", page_icon="️", layout="wide")
apply_custom_css()
page_header("Subscriptions", "Subscription CRUD, revenue, and real MySQL transaction demo")

tabs = st.tabs(["View Subscriptions", "Add Subscription", "Update Status", "Delete Subscription", "Active Subscriptions", "Revenue Dashboard", "Transaction Demo"])
user_labels, user_map = get_dropdown_options("SELECT user_id, username FROM users ORDER BY username", "username", "user_id")

join_sql = """
SELECT s.subscription_id, u.username, u.email, s.subscription_name, s.amount, s.payment_date, s.start_date, s.expiry_date, s.status
FROM subscriptions s JOIN users u ON s.user_id=u.user_id
"""
with tabs[0]:
    df = fetch_df(join_sql + " ORDER BY s.subscription_id DESC")
    status = st.selectbox("Status", ["All"] + sorted(df["status"].dropna().unique().tolist())) if not df.empty else "All"
    user = st.selectbox("User", ["All"] + sorted(df["username"].dropna().unique().tolist())) if not df.empty else "All"
    if status != "All":
        df = df[df["status"] == status]
    if user != "All":
        df = df[df["username"] == user]
    show_dataframe("Subscriptions", df)

with tabs[1]:
    with st.form("add_sub"):
        user = st.selectbox("User", user_labels) if user_labels else None
        name = st.text_input("Subscription name")
        amount = st.number_input("Amount", min_value=0.0)
        start = st.date_input("Start date")
        expiry = st.date_input("Expiry date")
        status = st.selectbox("Status", ["Active", "Pending", "Expired"])
        submitted = st.form_submit_button("Add Subscription")
    if submitted:
        if not user or not name.strip() or expiry < start:
            show_error("User, subscription name, valid amount, and expiry date after start date are required.")
        else:
            try:
                call_procedure("add_subscription", [user_map[user], name.strip(), amount, start, expiry, status])
            except Exception:
                execute_query("INSERT INTO subscriptions (user_id, subscription_name, amount, start_date, expiry_date, status) VALUES (%s,%s,%s,%s,%s,%s)", (user_map[user], name.strip(), amount, start, expiry, status))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[2]:
    labels, mapping = get_dropdown_options("SELECT subscription_id, CONCAT(subscription_name, ' - ', status) AS label FROM subscriptions ORDER BY subscription_id DESC", "label", "subscription_id")
    if labels:
        selected = st.selectbox("Subscription", labels)
        status = st.selectbox("New status", ["Active", "Pending", "Expired"])
        if st.button("Update Status"):
            try:
                call_procedure("update_subscription_status", [mapping[selected], status])
            except Exception:
                execute_query("UPDATE subscriptions SET status=%s WHERE subscription_id=%s", (status, mapping[selected]))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[3]:
    labels, mapping = get_dropdown_options("SELECT subscription_id, subscription_name FROM subscriptions ORDER BY subscription_id DESC", "subscription_name", "subscription_id")
    if labels:
        selected = st.selectbox("Delete subscription", labels)
        if st.checkbox("Confirm subscription deletion") and st.button("Delete Subscription"):
            execute_query("DELETE FROM subscriptions WHERE subscription_id=%s", (mapping[selected],))
            st.cache_data.clear()
            st.success("Saved to MySQL successfully.")
            st.rerun()

with tabs[4]:
    show_dataframe("Active Subscriptions", safe_fetch_view("view_active_subscriptions", join_sql + " WHERE s.status='Active'"))

with tabs[5]:
    revenue = fetch_df("""
        SELECT status, COUNT(*) AS subscription_count, SUM(amount) AS total_revenue,
               AVG(amount) AS average_amount, MAX(amount) AS highest_amount
        FROM subscriptions GROUP BY status
    """)
    show_dataframe("Revenue by Status", revenue)
    if not revenue.empty:
        st.plotly_chart(px.bar(revenue, x="status", y="total_revenue"), use_container_width=True)
        st.plotly_chart(px.pie(revenue, names="status", values="subscription_count"), use_container_width=True)
    monthly = fetch_df("SELECT DATE_FORMAT(start_date, '%Y-%m') AS month, SUM(amount) AS revenue FROM subscriptions GROUP BY month ORDER BY month")
    if not monthly.empty:
        st.plotly_chart(px.line(monthly, x="month", y="revenue", title="Monthly Revenue"), use_container_width=True)

with tabs[6]:
    with st.form("transaction_demo"):
        user = st.selectbox("Transaction user", user_labels) if user_labels else None
        name = st.text_input("Subscription name", value="Transaction Demo Plan")
        amount = st.number_input("Amount", min_value=0.0, value=999.0)
        start = st.date_input("Start date")
        expiry = st.date_input("Expiry date")
        payment_success = st.checkbox("Payment success")
        submitted = st.form_submit_button("Run Transaction")
    if submitted:
        if not user or not name.strip() or expiry < start:
            show_error("Valid transaction inputs are required.")
        else:
            conn = None
            cursor = None
            try:
                conn = get_connection()
                conn.start_transaction()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO subscriptions (user_id, subscription_name, amount, start_date, expiry_date, status) VALUES (%s,%s,%s,%s,%s,%s)",
                    (user_map[user], name.strip(), amount, start, expiry, "Active"),
                )
                inserted_id = cursor.lastrowid
                if payment_success:
                    conn.commit()
                    st.success(f"Transaction committed. Inserted subscription_id {inserted_id}.")
                else:
                    conn.rollback()
                    show_warning("Transaction rolled back. The subscription was not saved.")
                st.cache_data.clear()
                st.rerun()
            except Exception as exc:
                if conn:
                    conn.rollback()
                show_error(str(exc))
            finally:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()
