import sqlite3
from pathlib import Path
import pandas as pd
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def test_experiment_assignments_have_no_duplicates():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT customer_id, COUNT(*) AS total
        FROM experiment_assignment
        GROUP BY customer_id
        HAVING COUNT(*) > 1
        """,
        conn
    )

    conn.close()

    assert len(result) == 0


def test_both_experiment_groups_exist():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT DISTINCT experiment_group
        FROM experiment_assignment
        """,
        conn
    )

    conn.close()

    groups = set(result["experiment_group"])

    assert groups == {"control", "free_delivery"}


def test_experiment_customer_metrics_include_all_users():
    conn = get_connection()

    assignments = pd.read_sql_query(
        "SELECT COUNT(*) AS total FROM experiment_assignment",
        conn
    )

    metrics = pd.read_sql_query(
        "SELECT COUNT(*) AS total FROM experiment_customer_metrics",
        conn
    )

    conn.close()

    assert assignments.iloc[0]["total"] == metrics.iloc[0]["total"]


def test_no_negative_night_orders():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total
        FROM experiment_customer_metrics
        WHERE night_orders < 0
        """,
        conn
    )

    conn.close()

    assert result.iloc[0]["total"] == 0


def test_experiment_customer_metrics_have_no_missing_values():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total
        FROM experiment_customer_metrics
        WHERE customer_id IS NULL
           OR experiment_group IS NULL
           OR night_orders IS NULL
           OR variable_contribution IS NULL
        """,
        conn
    )

    conn.close()

    assert result.iloc[0]["total"] == 0


def test_weekly_metrics_have_valid_groups():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total
        FROM weekly_experiment_metrics
        WHERE experiment_group NOT IN ('control', 'free_delivery')
           OR week_number NOT BETWEEN 1 AND 8
        """,
        conn
    )

    conn.close()

    assert result.iloc[0]["total"] == 0


def test_weekly_metrics_have_expected_rows():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT COUNT(*) AS total
        FROM weekly_experiment_metrics
        """,
        conn
    )

    conn.close()

    assert result.iloc[0]["total"] == 16


def test_variable_contribution_calculation():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT
            experiment_group,
            SUM(variable_contribution) AS total_contribution
        FROM experiment_customer_metrics
        GROUP BY experiment_group
        """,
        conn
    )

    conn.close()

    values = dict(
        zip(
            result["experiment_group"],
            result["total_contribution"]
        )
    )

    assert abs(values["control"] - 803518.290799999) < 0.01
    assert abs(values["free_delivery"] - 542388.658) < 0.01


def test_experiment_group_user_counts():
    conn = get_connection()

    result = pd.read_sql_query(
        """
        SELECT
            experiment_group,
            COUNT(*) AS total_users
        FROM experiment_customer_metrics
        GROUP BY experiment_group
        """,
        conn
    )

    conn.close()

    values = dict(
        zip(
            result["experiment_group"],
            result["total_users"]
        )
    )

    assert values["control"] == 20902
    assert values["free_delivery"] == 21098
