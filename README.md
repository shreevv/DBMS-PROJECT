# FlexFlow - Fitness, Workout and Subscription Management System

FlexFlow is a MySQL-backed Streamlit DBMS project for managing users, roles, member profiles, workout plans, exercises, workout logs, subscriptions, reports, SQL concepts, transactions, indexes, and safe database metadata.

## Files

- `project.sql` - backend setup file for database, tables, data, views, stored procedures, foreign keys, and indexes.
- `project_queries.sql` - DBMS demo and report query file.
- `app.py` - main Streamlit landing page.
- `db_config.py` - MySQL connection settings.
- `db_utils.py` - MySQL connection, query, procedure, transaction, and SQL-file helpers.
- `ui_components.py` - shared Streamlit UI components and CSS.
- `pages/` - multipage frontend screens.
- `requirements.txt` - Python dependencies.

## MySQL Setup

1. Open MySQL Workbench.
2. Connect to connection `final`.
3. Use host `127.0.0.1`.
4. Use port `3306`.
5. Use user `root`.
6. Use password `10425`.
7. Open `project.sql`.
8. Execute `project.sql`.
9. Confirm `flexflow_db` appears.
10. Do not run `project_queries.sql` all at once. Use it for queries, screenshots, or through the app.

## Python Setup

```powershell
cd "C:\Users\sdutt\OneDrive\Desktop\DBMS"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## DBMS Concepts Covered

DDL, DML, DQL, primary keys, foreign keys, joins, group by, having, subqueries, aggregate functions, scalar functions, views, stored procedures, transactions, and indexes.

## SQL File Usage

`project.sql` is the backend setup source. The app does not run it automatically and does not modify it.

`project_queries.sql` is the DBMS demo and report source. The Reports, SQL Concepts, and Query File Explorer pages read it and run only safe SELECT/SHOW statements directly. Write operations are handled through controlled CRUD pages.
