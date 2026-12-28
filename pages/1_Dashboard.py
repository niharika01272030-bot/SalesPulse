
import streamlit as st
import pandas as pd
from db import get_connection
from utils.style import apply_styles

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesPulse | Dashboard",
    page_icon="📊",
    layout="wide"
)

apply_styles()

# =====================================
# LOGIN CHECK
# =====================================

if not st.session_state.get("logged_in", False):
    st.error("Please log in first.")
    st.stop()


# =====================================
# LOAD DATA
# =====================================

connection = get_connection()

try:
    df = pd.read_sql_query(
        "SELECT * FROM sales ORDER BY order_date DESC",
        connection
    )
finally:
    connection.close()

if not df.empty:
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("SalesPulse")

    st.write("Navigation")

    st.page_link("app.py", label="Login", icon="🏠")

    st.page_link(
        "pages/3_Sales_Management.py",
        label="Sales Management",
        icon="📋"
    )

    st.page_link(
        "pages/4_Reports.py",
        label="Reports & Analytics",
        icon="📈"
    )

    if st.session_state.get("user_role") == "admin":

        st.page_link(
            "pages/2_Upload_Data.py",
            label="Upload Sales Data",
            icon="📤"
        )

        st.page_link(
            "pages/5_User_Management.py",
            label="User Management",
            icon="👥"
        )

    st.divider()

    st.write(
        f"User: {st.session_state.get('user_name', 'User')}"
    )

    st.write(
        f"Role: {st.session_state.get('user_role', 'employee').title()}"
    )

    if st.button("Logout", use_container_width=True):
        for key in [
            "logged_in", "user_id", "user_name",
            "user_email", "user_role"
        ]:
            st.session_state.pop(key, None)

        st.switch_page("app.py")


# =====================================
# DASHBOARD HEADER
# =====================================

st.title("📊 Sales Dashboard")
st.write(
    f"Welcome back, {st.session_state.get('user_name', 'User')}!"
)
st.caption("Monitor your business performance and discover insights.")

st.divider()


# =====================================
# INTERACTIVE FILTERS
# =====================================

st.subheader("🔎 Filter Your Sales Data")

if not df.empty:

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        valid_dates = df["order_date"].dropna()

        if not valid_dates.empty:
            selected_dates = st.date_input(
                "Select date range",
                value=(
                    valid_dates.min().date(),
                    valid_dates.max().date()
                ),
                min_value=valid_dates.min().date(),
                max_value=valid_dates.max().date()
            )
        else:
            selected_dates = ()

    with filter_col2:
        selected_regions = st.multiselect(
            "Select region",
            options=sorted(df["region"].dropna().unique()),
            placeholder="All regions"
        )

    filter_col3, filter_col4 = st.columns(2)

    with filter_col3:
        selected_products = st.multiselect(
            "Select product",
            options=sorted(df["product"].dropna().unique()),
            placeholder="All products"
        )

    with filter_col4:
        selected_categories = st.multiselect(
            "Select category",
            options=sorted(df["category"].dropna().unique()),
            placeholder="All categories"
        )

    # Apply filters
    filtered_df = df.copy()

    if len(selected_dates) == 2:
        start_date, end_date = selected_dates

        filtered_df = filtered_df[
            (filtered_df["order_date"].dt.date >= start_date) &
            (filtered_df["order_date"].dt.date <= end_date)
        ]

    if selected_regions:
        filtered_df = filtered_df[
            filtered_df["region"].isin(selected_regions)
        ]

    if selected_products:
        filtered_df = filtered_df[
            filtered_df["product"].isin(selected_products)
        ]

    if selected_categories:
        filtered_df = filtered_df[
            filtered_df["category"].isin(selected_categories)
        ]

else:
    filtered_df = df.copy()
    st.info("Upload sales records to start analysing your business.")

st.divider()


# =====================================
# KPI CALCULATIONS
# =====================================

total_revenue = filtered_df["sales"].sum()
total_profit = filtered_df["profit"].sum()
total_orders = filtered_df["order_id"].nunique()

profit_margin = (
    total_profit / total_revenue * 100
    if total_revenue > 0 else 0
)


# =====================================
# KPI CARDS
# =====================================

st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{total_revenue:,.2f}")
col2.metric("Total Profit", f"₹{total_profit:,.2f}")
col3.metric("Total Orders", f"{total_orders:,}")
col4.metric("Profit Margin", f"{profit_margin:.2f}%")

st.caption(f"Showing {len(filtered_df):,} sales records after applying filters.")


# =====================================
# REVENUE CHART
# =====================================

st.divider()
st.subheader("📈 Revenue Overview")

if not filtered_df.empty:

    daily_revenue = (
        filtered_df.dropna(subset=["order_date"])
        .groupby("order_date")["sales"]
        .sum()
        .reset_index()
        .sort_values("order_date")
    )

    if not daily_revenue.empty:
        st.line_chart(
            daily_revenue,
            x="order_date",
            y="sales"
        )
    else:
        st.info("No valid dates available for the revenue chart.")

else:
    st.info("No sales records match your selected filters.")


# =====================================
# TOP PRODUCTS
# =====================================

st.divider()
st.subheader("🏆 Top Selling Products")

if not filtered_df.empty:

    top_products = (
        filtered_df.groupby("product")["quantity"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
    )

    st.bar_chart(top_products)

else:
    st.info("No product data available for the selected filters.")


# =====================================
# RECENT SALES
# =====================================

st.divider()
st.subheader("📋 Sales Transactions")

if not filtered_df.empty:

    display_df = filtered_df[
        [
            "order_id",
            "order_date",
            "product",
            "category",
            "region",
            "quantity",
            "sales",
            "profit"
        ]
    ].sort_values("order_date", ascending=False)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No transactions found.")


st.caption("SalesPulse Analytics | Business Intelligence Dashboard")
