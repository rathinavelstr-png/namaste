import os
import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine, text

st.set_page_config(page_title="Department Salary Dashboard", layout="wide")

# ---------------------------------------------------------------------------
# Database connection
# ---------------------------------------------------------------------------
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "company_db")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

DB_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


@st.cache_resource
def get_engine():
    return create_engine(DB_URL)


# ---------------------------------------------------------------------------
# Task 1: Department salary summary (SQL)
# ---------------------------------------------------------------------------
SUMMARY_QUERY = """
SELECT
    d.department_name,
    MAX(e.salary)              AS highest_salary,
    MIN(e.salary)              AS lowest_salary,
    ROUND(AVG(e.salary), 2)    AS average_salary,
    COUNT(e.employee_id)       AS employee_count
FROM employees e
JOIN departments d
    ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY d.department_name;
"""

# Pulls raw employee rows so we can rank them in pandas (Task 2)
EMPLOYEE_QUERY = """
SELECT
    d.department_name,
    e.employee_id,
    e.employee_name,
    e.salary
FROM employees e
JOIN departments d
    ON e.department_id = d.department_id;
"""


@st.cache_data(ttl=300)
def load_summary() -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(SUMMARY_QUERY), conn)


@st.cache_data(ttl=300)
def load_employees() -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(EMPLOYEE_QUERY), conn)


# ---------------------------------------------------------------------------
# Task 2: Rank employees by salary within each department (pandas)
# ---------------------------------------------------------------------------
def rank_employees(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["salary_rank"] = (
        df.groupby("department_name")["salary"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )
    return df.sort_values(["department_name", "salary_rank"])


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
st.title("📊 Department Salary Dashboard")

try:
    summary_df = load_summary()
    employees_df = load_employees()
    ranked_df = rank_employees(employees_df)
except Exception as e:
    st.error(f"Could not connect to the database: {e}")
    st.info("Set DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD env vars and retry.")
    st.stop()

# --- Department summary section ---
st.header("Department Summary")
st.dataframe(summary_df, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    fig_avg = px.bar(
        summary_df,
        x="department_name",
        y="average_salary",
        title="Average Salary by Department",
        labels={"department_name": "Department", "average_salary": "Average Salary"},
    )
    st.plotly_chart(fig_avg, use_container_width=True)

with col2:
    fig_range = px.bar(
        summary_df,
        x="department_name",
        y=["highest_salary", "lowest_salary"],
        barmode="group",
        title="Salary Range by Department",
        labels={"department_name": "Department", "value": "Salary"},
    )
    st.plotly_chart(fig_range, use_container_width=True)

fig_count = px.bar(
    summary_df,
    x="department_name",
    y="employee_count",
    title="Employee Count by Department",
    labels={"department_name": "Department", "employee_count": "Employees"},
)
st.plotly_chart(fig_count, use_container_width=True)

# --- Employee ranking section ---
st.header("Employee Salary Ranking")

departments = ["All"] + sorted(ranked_df["department_name"].unique().tolist())
selected_dept = st.selectbox("Filter by department", departments)

display_df = ranked_df if selected_dept == "All" else ranked_df[
    ranked_df["department_name"] == selected_dept
]

st.dataframe(
    display_df[["department_name", "employee_name", "salary", "salary_rank"]],
    use_container_width=True,
)
