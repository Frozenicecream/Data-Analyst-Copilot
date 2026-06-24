from agents.sql_agent import generate_sql
import streamlit as st
import pandas as pd
import plotly.express as px

from database.init_db import initialize_db
from utils.db import get_connection

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Data Analyst Copilot",
    layout="wide"
)

st.title("Data Analyst Copilot")

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.header("Database Controls and Status")

conn = None
db_status = "Not connected"

try:
    conn = get_connection()
    db_status = "Connected"
except Exception as e:
    db_status = f"Error: {e}"

st.sidebar.markdown(f"**DB Status:** {db_status}")

if st.sidebar.button("Initialize Database"):
    try:
        initialize_db()
        conn = get_connection()
        st.sidebar.success("Database initialized successfully.")
    except Exception as e:
        st.sidebar.error(f"Database error: {e}")

if conn is None:
    st.error("No database connection available.")
    st.stop()

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data(ttl=600)
def load_data():

    query = """
    SELECT
        order_date,
        region,
        category,
        revenue,
        order_id
    FROM orders
    """

    df = pd.read_sql_query(
        query,
        conn,
        parse_dates=["order_date"]
    )

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# --------------------------------------------------
# FILTERS
# --------------------------------------------------

st.sidebar.header("Filters")

min_date = df["order_date"].min()
max_date = df["order_date"].max()

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

regions = sorted(df["region"].dropna().unique())
categories = sorted(df["category"].dropna().unique())

selected_regions = st.sidebar.multiselect(
    "Regions",
    regions,
    default=regions
)

selected_categories = st.sidebar.multiselect(
    "Categories",
    categories,
    default=categories
)

filtered = df[
    (df["order_date"] >= pd.to_datetime(date_range[0])) &
    (df["order_date"] <= pd.to_datetime(date_range[1])) &
    (df["region"].isin(selected_regions)) &
    (df["category"].isin(selected_categories))
]

# --------------------------------------------------
# KPIs
# --------------------------------------------------

st.header("KPIs")

total_revenue = filtered["revenue"].sum()
total_orders = filtered["order_id"].nunique()

avg_order_value = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.2f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders}"
)

col3.metric(
    "Avg Order Value",
    f"${avg_order_value:,.2f}"
)

# --------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------

st.header("Business Insights")

# Revenue by Region

region_df = (
    filtered.groupby("region")["revenue"]
    .sum()
    .reset_index()
    .sort_values("revenue", ascending=False)
)

fig_region = px.bar(
    region_df,
    x="region",
    y="revenue",
    title="Revenue by Region"
)

st.plotly_chart(
    fig_region,
    use_container_width=True
)

# Revenue by Category

category_df = (
    filtered.groupby("category")["revenue"]
    .sum()
    .reset_index()
)

fig_category = px.pie(
    category_df,
    names="category",
    values="revenue",
    title="Revenue by Category"
)

st.plotly_chart(
    fig_category,
    use_container_width=True
)

# Revenue Trend

trend_df = (
    filtered.groupby("order_date")["revenue"]
    .sum()
    .reset_index()
)

fig_trend = px.line(
    trend_df,
    x="order_date",
    y="revenue",
    title="Revenue Trend Over Time"
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)
# ==================================================
# AI DATA ANALYST COPILOT
# ==================================================

st.header("AI Data Analyst Copilot")

question = st.text_input(
    "Ask a business question",
    placeholder="Example: Show revenue by region"
)

if question:

    sql = generate_sql(question)

    if sql:

        st.subheader("Generated SQL")

        st.code(sql, language="sql")

        try:

            result = pd.read_sql_query(sql, conn)

            st.subheader("Results")

            st.dataframe(result)

            if (
                "region" in result.columns
                and "total_revenue" in result.columns
            ):

                fig = px.bar(
                    result,
                    x="region",
                    y="total_revenue",
                    title="Revenue by Region"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            elif (
                "category" in result.columns
                and "total_revenue" in result.columns
            ):

                fig = px.pie(
                    result,
                    names="category",
                    values="total_revenue",
                    title="Revenue by Category"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            elif (
                "order_date" in result.columns
                and "total_revenue" in result.columns
            ):

                result["order_date"] = pd.to_datetime(
                    result["order_date"]
                )

                fig = px.line(
                    result,
                    x="order_date",
                    y="total_revenue",
                    title="Revenue Trend"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        except Exception as e:

            st.error(
                f"Error executing generated SQL: {e}"
            )

    else:

        st.warning(
            "Try: revenue by region, category, trend, top products"
        )
# --------------------------------------------------
# REVENUE OVER TIME
# --------------------------------------------------

st.header("Revenue Over Time")

time_granularity = st.radio(
    "Time Granularity",
    ["Daily", "Weekly"],
    horizontal=True,
    index=1
)

df_time = filtered.copy()

if time_granularity == "Weekly":
    df_time["period"] = (
        df_time["order_date"]
        .dt.to_period("W")
        .apply(lambda r: r.start_time)
    )
else:
    df_time["period"] = df_time["order_date"]

rev_time = (
    df_time
    .groupby("period")["revenue"]
    .sum()
    .reset_index()
)

fig_time = px.line(
    rev_time,
    x="period",
    y="revenue",
    title=f"Revenue by {time_granularity}"
)

st.plotly_chart(
    fig_time,
    use_container_width=True
)

# --------------------------------------------------
# CATEGORY VS REGION
# --------------------------------------------------

st.header("Revenue by Category and Region")

rev_cat_reg = (
    filtered
    .groupby(["category", "region"])["revenue"]
    .sum()
    .reset_index()
)

fig_bar = px.bar(
    rev_cat_reg,
    x="category",
    y="revenue",
    color="region",
    barmode="group",
    title="Revenue by Category and Region"
)

st.plotly_chart(
    fig_bar,
    use_container_width=True
)

# --------------------------------------------------
# SQL EDITOR
# --------------------------------------------------

st.header("SQL Editor")

default_sql = """
SELECT
    order_date,
    region,
    category,
    revenue,
    order_id
FROM orders
LIMIT 50
"""

sql_query = st.text_area(
    "Write SQL Query",
    value=default_sql,
    height=150
)

run_query = st.button("Run Query")

if run_query:

    try:

        result = pd.read_sql_query(
            sql_query,
            conn,
            parse_dates=["order_date"]
        )

        st.success(
            f"Query executed successfully. {len(result)} rows returned."
        )

        st.dataframe(result)

    except Exception as e:

        st.error(
            f"Error executing query: {e}"
        )

# --------------------------------------------------
# SAMPLE QUERIES
# --------------------------------------------------

with st.expander("Sample Queries"):

    st.markdown("""
### Revenue by Region

```sql
SELECT region,
       SUM(revenue) AS total_revenue
FROM orders
GROUP BY region;
SELECT category,
       AVG(revenue) AS avg_revenue
FROM orders
GROUP BY category;
SELECT *
FROM orders
ORDER BY revenue DESC
LIMIT 20;
""")
