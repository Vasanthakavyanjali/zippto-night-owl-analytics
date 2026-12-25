
import sqlite3
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "zippto.db"

DATASET_URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"


def create_database():

    raw_dir = BASE_DIR / "data" / "raw"
    extract_dir = raw_dir / "dataset"
    zip_path = raw_dir / "zippto_dataset.zip"

    raw_dir.mkdir(parents=True, exist_ok=True)

    # Download the dataset if it is not available
    if not zip_path.exists():
        urllib.request.urlretrieve(DATASET_URL, zip_path)

    # Extract the dataset
    if not extract_dir.exists():
        extract_dir.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_dir)

    # Locate the CSV files
    orders_file = next(extract_dir.rglob("orders.csv"), None)

    if orders_file is None:
        raise FileNotFoundError("orders.csv not found in downloaded dataset")

    data_dir = orders_file.parent

    csv_files = {
        "orders": "orders.csv",
        "customers": "customers.csv",
        "stores": "stores.csv",
        "riders": "riders.csv",
        "experiment_assignment": "experiment_assignment.csv",
        "cost_rider_by_hour": "cost_rider_by_hour.csv"
    }

    # Create database
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)

    try:
        for table_name, file_name in csv_files.items():

            file_path = data_dir / file_name

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Required dataset file not found: {file_name}"
                )

            df = pd.read_csv(file_path)

            df.to_sql(
                table_name,
                conn,
                if_exists="replace",
                index=False
            )

        # Run the existing SQL cleaning script
        cleaning_sql = BASE_DIR / "sql" / "02_data_cleaning.sql"

        with open(cleaning_sql, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

    finally:
        conn.close()

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background-color: #171923;
    }

    [data-testid="stSidebar"] h1 {
        color: #FFFFFF;
    }

    [data-testid="stSidebar"] label {
        color: #E2E8F0;
    }

    [data-testid="stMetric"] {
        background-color: #202735;
        padding: 18px;
        border-radius: 10px;
        border: 1px solid #343D4D;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #FFFFFF;
    }

    .subtitle {
        color: #A0AEC0;
        font-size: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 3. DATABASE CONNECTION AND DATA LOADING
# ==================================================

@st.cache_data
def load_data():

    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT
        o.order_id,
        o.customer_id,
        o.store_id,
        o.city,
        DATE(o.created_at_ist) AS order_date,

        CAST(
            strftime('%H', o.created_at_ist)
            AS INTEGER
        ) AS order_hour,

        o.gmv,
        o.discount,
        o.delivery_fee,
        o.promised_minutes,
        o.delivered_minutes,

        COALESCE(r.gmv, 0) AS refund_gmv,
        COALESCE(r.discount, 0) AS refund_discount,
        COALESCE(r.delivery_fee, 0) AS refund_delivery_fee,

        0.22 * (
            o.gmv - o.discount
            + COALESCE(r.gmv, 0)
            - COALESCE(r.discount, 0)
        )
        + o.delivery_fee
        + COALESCE(r.delivery_fee, 0) AS net_revenue,

        c.rider_cost_per_order AS rider_cost,

        7.0 AS packaging_cost,

        a.experiment_group

    FROM cleaned_orders o

    LEFT JOIN cleaned_orders r
        ON r.order_id = o.order_id || '-R'
       AND r.status = 'REFUNDED'

    LEFT JOIN cost_rider_by_hour c
        ON c.hour = CAST(
            strftime('%H', o.created_at_ist)
            AS INTEGER
        )

    LEFT JOIN experiment_assignment a
        ON a.customer_id = o.customer_id

    WHERE o.status = 'DELIVERED'
      AND DATE(o.created_at_ist)
          BETWEEN '2026-09-28' AND '2026-11-22'
    """

    df = pd.read_sql_query(query, conn)

    stores = pd.read_sql_query(
        """
        SELECT city, night_enabled
        FROM stores
        """,
        conn
    )

    conn.close()

    df["order_date"] = pd.to_datetime(df["order_date"])

    df["week_number"] = (
        (
            df["order_date"]
            - pd.Timestamp("2026-09-28")
        ).dt.days // 7
    ) + 1

    df["hour_band"] = df["order_hour"].apply(
        lambda hour: "Night" if hour < 4 else "Day"
    )

    df["variable_contribution"] = (
        df["net_revenue"]
        - df["rider_cost"]
        - df["packaging_cost"]
    )

    df["on_time"] = (
        df["delivered_minutes"]
        <= df["promised_minutes"]
    )

    return df, stores
def database_is_ready():

    if not DB_PATH.exists():
        return False

    conn = sqlite3.connect(DB_PATH)

    try:
        result = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'cleaned_orders'
        """).fetchone()

        return result is not None

    finally:
        conn.close()

try:
    if not database_is_ready():

        with st.spinner(
            "Setting up Zippto database. Please wait..."
        ):
            create_database()

    df, stores = load_data()

except Exception as error:
    st.error(f"Database setup error: {error}")
    st.stop()


# ==================================================
# 4. DASHBOARD HEADER
# ==================================================

st.markdown(
    '<div class="main-title">🌙 Zippto Night Owl Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Late-night delivery performance, customer behaviour '
    'and profitability | 28 September – 22 November 2026'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ==================================================
# 5. MULTISELECT SIDEBAR FILTERS
# ==================================================

st.sidebar.title("⚙️ Dashboard Filters")

st.sidebar.caption("Customize your analysis")

st.sidebar.divider()


# CITY FILTER

st.sidebar.markdown("### 📍 LOCATION")

city_values = sorted(
    df["city"].dropna().unique().tolist()
)

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    options=["All Cities"] + city_values,
    default=["All Cities"],
    label_visibility="collapsed"
)

st.sidebar.divider()


# WEEK FILTER

st.sidebar.markdown("### 📅 TIME PERIOD")

week_values = sorted(
    df["week_number"].dropna().astype(int).unique().tolist()
)

week_options = ["All Weeks"] + [
    f"Week {week}" for week in week_values
]

selected_weeks = st.sidebar.multiselect(
    "Select Weeks",
    options=week_options,
    default=["All Weeks"],
    label_visibility="collapsed"
)

st.sidebar.divider()


# HOUR BAND FILTER

st.sidebar.markdown("### 🕒 ORDER TIMING")

selected_hours = st.sidebar.multiselect(
    "Select Hour Bands",
    options=["All Hours", "Day", "Night"],
    default=["All Hours"],
    label_visibility="collapsed"
)

st.sidebar.divider()


# EXPERIMENT GROUP FILTER

st.sidebar.markdown("### 🧪 EXPERIMENT GROUP")

selected_groups = st.sidebar.multiselect(
    "Select Experiment Groups",
    options=["All Groups", "Control", "Free Delivery"],
    default=["All Groups"],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.caption(
    "Remove the All option to select individual values."
)

st.sidebar.caption(
    "Zippto Night Owl Analytics | 2026"
)


# ==================================================
# 6. APPLY MULTIPLE FILTERS
# ==================================================

filtered = df.copy()

base_filtered = df.copy()


# CITY FILTER

if "All Cities" not in selected_cities and selected_cities:

    filtered = filtered[
        filtered["city"].isin(selected_cities)
    ]

    base_filtered = base_filtered[
        base_filtered["city"].isin(selected_cities)
    ]


# WEEK FILTER

if "All Weeks" not in selected_weeks and selected_weeks:

    selected_week_numbers = [
        int(week.replace("Week ", ""))
        for week in selected_weeks
    ]

    filtered = filtered[
        filtered["week_number"].isin(selected_week_numbers)
    ]

    base_filtered = base_filtered[
        base_filtered["week_number"].isin(selected_week_numbers)
    ]

else:

    selected_week_numbers = week_values


# HOUR FILTER

if "All Hours" not in selected_hours and selected_hours:

    filtered = filtered[
        filtered["hour_band"].isin(selected_hours)
    ]

    base_filtered = base_filtered[
        base_filtered["hour_band"].isin(selected_hours)
    ]


# EXPERIMENT GROUP FILTER

if "All Groups" not in selected_groups and selected_groups:

    group_mapping = {
        "Control": "control",
        "Free Delivery": "free_delivery"
    }

    selected_group_values = [
        group_mapping[group]
        for group in selected_groups
    ]

    filtered = filtered[
        filtered["experiment_group"].isin(
            selected_group_values
        )
    ]


# ==================================================
# 7. FIXED NIGHT STORE COST ALLOCATION
# ==================================================

selected_dates = pd.date_range(
    "2026-09-28",
    "2026-11-22",
    freq="D"
)

selected_dates = [
    date for date in selected_dates
    if (
        (date - pd.Timestamp("2026-09-28")).days // 7 + 1
    ) in selected_week_numbers
]


enabled_stores = stores[
    stores["night_enabled"] == 1
]

if "All Cities" not in selected_cities and selected_cities:

    enabled_stores = enabled_stores[
        enabled_stores["city"].isin(selected_cities)
    ]


total_fixed_cost = (
    len(enabled_stores)
    * len(selected_dates)
    * 2300
)


all_night_orders = len(
    base_filtered[
        base_filtered["hour_band"] == "Night"
    ]
)

selected_night_orders = len(
    filtered[
        filtered["hour_band"] == "Night"
    ]
)


allocated_fixed_cost = (
    total_fixed_cost
    * selected_night_orders
    / all_night_orders
    if all_night_orders > 0
    else 0
)


# ==================================================
# 8. KPI CALCULATIONS
# ==================================================

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

aov = (
    total_gmv / total_orders
    if total_orders > 0
    else 0
)

variable_contribution = filtered[
    "variable_contribution"
].sum()

total_contribution = (
    variable_contribution - allocated_fixed_cost
)

margin_per_order = (
    total_contribution / total_orders
    if total_orders > 0
    else 0
)


# ==================================================
# 9. KPI CARDS
# ==================================================

st.subheader("Overall Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Gross GMV",
    f"₹{total_gmv:,.2f}"
)

col3.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

col4.metric(
    "Contribution Margin / Order",
    f"₹{margin_per_order:,.2f}"
)

st.divider()


# ==================================================
# 10. DASHBOARD TABS
# ==================================================

overview, city_tab, trends, customer_tab, details = st.tabs(
    [
        "📊 Overview",
        "🏙️ City Analysis",
        "📈 Trends",
        "👥 Customer & Delivery",
        "📋 Order Details"
    ]
)


# ==================================================
# TAB 1: OVERVIEW
# ==================================================

with overview:

    st.subheader("Day vs Night Performance")

    if not filtered.empty:

        band_summary = filtered.groupby(
            "hour_band"
        ).agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum"),
            variable_contribution=(
                "variable_contribution", "sum"
            )
        ).reset_index()

        night_rows = (
            band_summary["hour_band"] == "Night"
        )

        band_summary.loc[
            night_rows,
            "variable_contribution"
        ] -= allocated_fixed_cost

        band_summary["aov"] = (
            band_summary["gmv"]
            / band_summary["orders"]
        )

        band_summary["margin_per_order"] = (
            band_summary["variable_contribution"]
            / band_summary["orders"]
        )

        st.dataframe(
            band_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Orders: Day vs Night")

        st.bar_chart(
            band_summary,
            x="hour_band",
            y="orders"
        )

        st.subheader("Revenue and Contribution")

        st.bar_chart(
            band_summary,
            x="hour_band",
            y=[
                "net_revenue",
                "variable_contribution"
            ]
        )

    else:

        st.info("No data available for selected filters.")


# ==================================================
# TAB 2: CITY ANALYSIS
# ==================================================

with city_tab:

    st.subheader("City-wise Performance")

    if not filtered.empty:

        city_summary = filtered.groupby(
            "city"
        ).agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            variable_contribution=(
                "variable_contribution", "sum"
            )
        ).reset_index()

        city_summary["aov"] = (
            city_summary["gmv"]
            / city_summary["orders"]
        )

        city_summary["margin_per_order"] = (
            city_summary["variable_contribution"]
            / city_summary["orders"]
        )

        st.subheader("Delivered Orders by City")

        st.bar_chart(
            city_summary,
            x="city",
            y="orders"
        )

        st.subheader("City Financial Summary")

        st.dataframe(
            city_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "City contribution is variable contribution "
            "before fixed night store costs."
        )

    else:

        st.info("No city data available.")


# ==================================================
# TAB 3: TRENDS
# ==================================================

with trends:

    st.subheader("Hourly Order Trends")

    if not filtered.empty:

        hourly_summary = (
            filtered.groupby("order_hour")
            .agg(
                orders=("order_id", "count")
            )
            .reset_index()
        )

        st.line_chart(
            hourly_summary,
            x="order_hour",
            y="orders"
        )

    st.divider()

    st.subheader("Weekly Order Trends")

    if not filtered.empty:

        weekly_summary = filtered.groupby(
            ["week_number", "experiment_group"]
        ).agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            variable_contribution=(
                "variable_contribution", "sum"
            )
        ).reset_index()

        weekly_chart = weekly_summary.pivot(
            index="week_number",
            columns="experiment_group",
            values="orders"
        )

        st.line_chart(weekly_chart)

        st.dataframe(
            weekly_summary.round(2),
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# TAB 4: CUSTOMER AND DELIVERY
# ==================================================

with customer_tab:

    st.subheader("Customer Behaviour")

    night_data = filtered[
        filtered["hour_band"] == "Night"
    ]

    customer_orders = night_data.groupby(
        "customer_id"
    )["order_id"].count()

    night_customers = len(customer_orders)

    repeat_customers = (
        customer_orders >= 2
    ).sum()

    repeat_rate = (
        repeat_customers / night_customers * 100
        if night_customers > 0
        else 0
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Night Customers",
        f"{night_customers:,}"
    )

    col2.metric(
        "Night Repeat Rate",
        f"{repeat_rate:.2f}%"
    )

    st.divider()

    st.subheader("Delivery Performance")

    valid_delivery = filtered[
        filtered["delivered_minutes"].notna()
        & filtered["promised_minutes"].notna()
    ]

    on_time_rate = (
        valid_delivery["on_time"].mean() * 100
        if not valid_delivery.empty
        else 0
    )

    st.metric(
        "Overall On-time Delivery",
        f"{on_time_rate:.2f}%"
    )

    if not valid_delivery.empty:

        delivery_summary = valid_delivery.groupby(
            "hour_band"
        ).agg(
            total_orders=("order_id", "count"),
            on_time_orders=("on_time", "sum")
        ).reset_index()

        delivery_summary["on_time_pct"] = (
            delivery_summary["on_time_orders"]
            / delivery_summary["total_orders"]
            * 100
        )

        st.dataframe(
            delivery_summary.round(2),
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# TAB 5: ORDER DETAILS
# ==================================================

with details:

    st.subheader("Order-Level Details")

    display_columns = [
        "order_id",
        "customer_id",
        "city",
        "order_date",
        "order_hour",
        "hour_band",
        "gmv",
        "net_revenue",
        "rider_cost",
        "experiment_group"
    ]

    st.dataframe(
        filtered[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered):,} delivered orders."
    )


# ==================================================
# 11. FOOTER
# ==================================================

st.divider()

st.caption(
    "Zippto Night Owl Analytics | "
    "Source: SQLite Database | "
    "Analysis period: 28 September – 22 November 2026"
)
