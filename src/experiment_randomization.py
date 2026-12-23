
import sqlite3
import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto.db"

conn = sqlite3.connect(DB_PATH)

customers = pd.read_sql_query(
    "SELECT customer_id, city, signup_date FROM customers",
    conn
)

assignment = pd.read_sql_query(
    "SELECT customer_id, experiment_group FROM experiment_assignment",
    conn
)

conn.close()

df = assignment.merge(
    customers,
    on="customer_id",
    how="left"
)

# City balance test
city_table = pd.crosstab(
    df["city"],
    df["experiment_group"]
)

city_chi2, city_p, city_dof, city_expected = chi2_contingency(
    city_table
)

print("\nCITY DISTRIBUTION")
print(city_table)
print("Chi-square:", round(city_chi2, 4))
print("P-value:", round(city_p, 6))


# Signup month balance test
df["signup_month"] = pd.to_datetime(
    df["signup_date"]
).dt.to_period("M").astype(str)

month_table = pd.crosstab(
    df["signup_month"],
    df["experiment_group"]
)

month_chi2, month_p, month_dof, month_expected = chi2_contingency(
    month_table
)

print("\nSIGNUP MONTH DISTRIBUTION")
print(month_table)
print("Chi-square:", round(month_chi2, 4))
print("P-value:", round(month_p, 6))


print("\nINTERPRETATION")

if city_p >= 0.05:
    print("City distribution: No statistically significant imbalance.")
else:
    print("City distribution: Statistically significant imbalance.")

if month_p >= 0.05:
    print("Signup month: No statistically significant imbalance.")
else:
    print("Signup month: Statistically significant imbalance.")
