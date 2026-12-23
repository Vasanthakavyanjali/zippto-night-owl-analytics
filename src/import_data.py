
import pandas as pd
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw" / "1797833337810-zippto_night_owl_v1.1"

DB_PATH = BASE_DIR / "zippto.db"

conn = sqlite3.connect(DB_PATH)

csv_files = {
    "orders": "orders.csv",
    "customers": "customers.csv",
    "stores": "stores.csv",
    "riders": "riders.csv",
    "experiment_assignment": "experiment_assignment.csv",
    "cost_rider_by_hour": "cost_rider_by_hour.csv"
}

for table_name, file_name in csv_files.items():
    file_path = DATA_DIR / file_name

    df = pd.read_csv(file_path)

    df.to_sql(table_name, conn, if_exists="replace", index=False)

    print(f"{table_name}: {len(df)} rows imported")

conn.close()

print("All CSV files imported successfully!")
