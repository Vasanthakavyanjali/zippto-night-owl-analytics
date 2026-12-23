
import sqlite3
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto.db"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql_query(
    """
    SELECT
        experiment_group,
        night_orders,
        night_gmv,
        variable_contribution
    FROM experiment_customer_metrics
    """,
    conn
)

conn.close()

control = df[df["experiment_group"] == "control"]
free = df[df["experiment_group"] == "free_delivery"]


def welch_test(control_values, free_values, metric_name):

    control_values = control_values.dropna()
    free_values = free_values.dropna()

    difference = free_values.mean() - control_values.mean()

    test = stats.ttest_ind(
        free_values,
        control_values,
        equal_var=False
    )

    n1 = len(free_values)
    n2 = len(control_values)

    se = (
        free_values.var(ddof=1) / n1
        + control_values.var(ddof=1) / n2
    ) ** 0.5

    df_welch = (
        (free_values.var(ddof=1) / n1
         + control_values.var(ddof=1) / n2) ** 2
        /
        (
            (free_values.var(ddof=1) / n1) ** 2 / (n1 - 1)
            +
            (control_values.var(ddof=1) / n2) ** 2 / (n2 - 1)
        )
    )

    critical_value = stats.t.ppf(0.975, df_welch)

    lower = difference - critical_value * se
    upper = difference + critical_value * se

    print(f"\n{metric_name}")
    print("Control mean:", round(control_values.mean(), 4))
    print("Free delivery mean:", round(free_values.mean(), 4))
    print("Difference (Free - Control):", round(difference, 4))
    print("95% CI:", round(lower, 4), "to", round(upper, 4))
    print("P-value:", round(test.pvalue, 6))


# 1. Night conversion
control_buyers = (control["night_orders"] > 0).sum()
free_buyers = (free["night_orders"] > 0).sum()

control_users = len(control)
free_users = len(free)

counts = [free_buyers, control_buyers]
sample_sizes = [free_users, control_users]

z_stat, p_value = proportions_ztest(
    counts,
    sample_sizes
)

p_free = free_buyers / free_users
p_control = control_buyers / control_users

difference = p_free - p_control

se = (
    p_free * (1 - p_free) / free_users
    + p_control * (1 - p_control) / control_users
) ** 0.5

print("\nNIGHT CONVERSION")
print("Control:", round(p_control * 100, 2), "%")
print("Free delivery:", round(p_free * 100, 2), "%")
print("Difference:", round(difference * 100, 2), "percentage points")
print(
    "95% CI:",
    round((difference - 1.96 * se) * 100, 2),
    "to",
    round((difference + 1.96 * se) * 100, 2),
    "percentage points"
)
print("Z-statistic:", round(z_stat, 4))
print("P-value:", round(p_value, 6))


# 2. Orders per assigned user
welch_test(
    control["night_orders"],
    free["night_orders"],
    "ORDERS PER ASSIGNED USER"
)


# 3. Variable contribution per assigned user
welch_test(
    control["variable_contribution"],
    free["variable_contribution"],
    "VARIABLE CONTRIBUTION PER ASSIGNED USER"
)


# 4. Average order value per night buyer
control_buyers_df = control[control["night_orders"] > 0].copy()
free_buyers_df = free[free["night_orders"] > 0].copy()

control_aov = (
    control_buyers_df["night_gmv"]
    / control_buyers_df["night_orders"]
)

free_aov = (
    free_buyers_df["night_gmv"]
    / free_buyers_df["night_orders"]
)

welch_test(
    control_aov,
    free_aov,
    "AOV PER NIGHT BUYER"
)
