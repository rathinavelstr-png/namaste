# Department Salary Dashboard

A dashboard that summarizes employee salaries by department and ranks
employees by salary within each department.

## Features

1. **Department Salary Summary** — highest, lowest, average salary, and
   employee count per department (via SQL query against the `employees`
   and `departments` tables).
2. **Employee Salary Ranking** — ranks employees by salary within their
   department using pandas.

## Requirements

- Python 3.10+
- PostgreSQL (or update the connection string for your database)

## Setup

```bash
pip install -r requirements.txt
```

## Database Connection

Update your database credentials as environment variables before running:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=company_db
export DB_USER=your_user
export DB_PASSWORD=your_password
```

## Run the Dashboard

```bash
streamlit run app.py
```

## Project Structure

```
.
├── app.py              # Streamlit dashboard (SQL summary + salary ranking)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Core Logic

**Department Summary (SQL):**
```sql
SELECT 
    d.department_name,
    MAX(e.salary)              AS highest_salary,
    MIN(e.salary)              AS lowest_salary,
    ROUND(AVG(e.salary), 2)    AS average_salary,
    COUNT(e.employee_id)       AS employee_count
FROM employees e
JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY d.department_name;
```

**Salary Ranking (Python):**
```python
df['salary_rank'] = (
    df.groupby('department_name')['salary']
      .rank(method='dense', ascending=False)
      .astype(int)
)
```

## Notes

- `app.py` is not included here — this package contains only the
  `requirements.txt` and `README.md` as requested. Add your `app.py`
  (Streamlit UI wiring up the SQL query and the ranking logic above) to
  complete the project.
