
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto.db"


def test_database_exists():
    assert DB_PATH.exists()


def test_all_tables_exist():
    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tables = [row[0] for row in cursor.fetchall()]

    expected_tables = [
        "orders",
        "customers",
        "stores",
        "riders",
        "experiment_assignment",
        "cost_rider_by_hour"
    ]

    for table in expected_tables:
        assert table in tables

    conn.close()


def test_imported_row_counts():
    conn = sqlite3.connect(DB_PATH)

    expected_counts = {
        "orders": 340249,
        "customers": 42000,
        "stores": 28,
        "riders": 240,
        "experiment_assignment": 42000,
        "cost_rider_by_hour": 24
    }

    for table, expected_count in expected_counts.items():

        cursor = conn.cursor()

        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        actual_count = cursor.fetchone()[0]

        assert actual_count == expected_count

    conn.close()
