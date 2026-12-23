
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def test_cleaned_row_count():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM cleaned_orders")

    assert cursor.fetchone()[0] == 335647

    conn.close()


def test_no_duplicate_order_ids():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT order_id
            FROM cleaned_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        )
    """)

    assert cursor.fetchone()[0] == 0

    conn.close()


def test_no_test_orders():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM cleaned_orders
        WHERE is_test = 1
    """)

    assert cursor.fetchone()[0] == 0

    conn.close()


def test_standardised_cities():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT city
        FROM cleaned_orders
    """)

    cities = {row[0] for row in cursor.fetchall()}

    expected = {
        "Bengaluru",
        "Gurugram",
        "Hyderabad",
        "Mumbai"
    }

    assert cities == expected

    conn.close()


def test_no_missing_timestamps():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM cleaned_orders
        WHERE created_at_ist IS NULL
    """)

    assert cursor.fetchone()[0] == 0

    conn.close()


def test_status_counts():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT status, COUNT(*)
        FROM cleaned_orders
        GROUP BY status
    """)

    actual = dict(cursor.fetchall())

    expected = {
        "DELIVERED": 316981,
        "REFUNDED": 10005,
        "CANCELLED": 8661
    }

    assert actual == expected

    conn.close()


def test_legacy_timestamps_converted_to_ist():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM cleaned_orders c
        JOIN orders o
          ON c.order_id = o.order_id
         AND c.source_system = o.source_system
        WHERE c.source_system = 'legacy_pos'
          AND c.created_at_ist != datetime(
              substr(o.created_at, 1, 19),
              '+5 hours',
              '+30 minutes'
          )
    """)

    assert cursor.fetchone()[0] == 0

    conn.close()
