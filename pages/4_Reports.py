
import streamlit as st
import pandas as pd
from io import BytesIO
from db import get_connection
from utils.style import apply_styles


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesPulse | Reports",
    page_icon="📈",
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
# LOAD SALES DATA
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
# HEADER
# =====================================

st.title("📈 Reports & Analytics")

st.write(
    "Analyse your business performance and download detailed sales reports."
)

st.divider()


# =====================================
# FILTERS
# =====================================

st.subheader("🔎 Report Filters")

if df.empty:

    st.info("No sales data available. Upload sales records to generate reports.")
    filtered_df = df.copy()

else:

    col1, col2 = st.columns(2)

    valid_dates = df["order_date"].dropna()

    with col1:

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

    with col2:

        selected_region = st.multiselect(
            "Select region",
            sorted(df["region"].dropna().unique()),
            placeholder="All regions"
        )

    col3, col4 = st.columns(2)

    with col3:

        selected_product = st.multiselect(
            "Select product",
            sorted(df["product"].dropna().unique()),
            placeholder="All products"
        )

    with col4:

        selected_category = st.multiselect(
            "Select category",
            sorted(df["category"].dropna().unique()),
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

    if selected_region:

        filtered_df = filtered_df[
            filtered_df["region"].isin(selected_region)
        ]

    if selected_product:

        filtered_df = filtered_df[
            filtered_df["product"].isin(selected_product)
        ]

    if selected_category:

        filtered_df = filtered_df[
            filtered_df["category"].isin(selected_category)
        ]


# =====================================
# KEY PERFORMANCE INDICATORS
# =====================================

st.divider()
st.subheader("📊 Report Summary")

total_revenue = filtered_df["sales"].sum()
total_profit = filtered_df["profit"].sum()
total_orders = filtered_df["order_id"].nunique()

profit_margin = (
    total_profit / total_revenue * 100
    if total_revenue > 0 else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"₹{total_revenue:,.2f}")
c2.metric("Total Profit", f"₹{total_profit:,.2f}")
c3.metric("Total Orders", f"{total_orders:,}")
c4.metric("Profit Margin", f"{profit_margin:.2f}%")


# =====================================
# MONTHLY SALES REPORT
# =====================================

st.divider()
st.subheader("📅 Monthly Sales Report")

if not filtered_df.empty:

    monthly_data = filtered_df.dropna(
        subset=["order_date"]
    ).copy()

    if not monthly_data.empty:

        monthly_data["Month"] = (
            monthly_data["order_date"].dt.to_period("M").astype(str)
        )

        monthly_report = (
            monthly_data.groupby("Month")
            .agg(
                Revenue=("sales", "sum"),
                Profit=("profit", "sum"),
                Orders=("order_id", "nunique")
            )
            .reset_index()
        )

        st.dataframe(
            monthly_report,
            use_container_width=True,
            hide_index=True
        )

        
        st.bar_chart(
    monthly_report,
    x="Month",
    y=["Revenue", "Profit"],
    use_container_width=True
)


    else:
        st.info("No valid dates available for monthly analysis.")

else:
    st.info("No records match your selected filters.")



# =====================================
# YEARLY SALES REPORT
# =====================================

st.divider()
st.subheader("📆 Yearly Sales Report")

if not filtered_df.empty:

    yearly_data = filtered_df.dropna(
        subset=["order_date"]
    ).copy()

    if not yearly_data.empty:

        yearly_data["Year"] = (
            yearly_data["order_date"].dt.year
        )

        yearly_report = (
            yearly_data.groupby("Year")
            .agg(
                Revenue=("sales", "sum"),
                Profit=("profit", "sum"),
                Orders=("order_id", "nunique")
            )
            .reset_index()
        )

        yearly_report["Year"] = (
            yearly_report["Year"].astype(str)
        )

        st.dataframe(
            yearly_report,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            yearly_report,
            x="Year",
            y=["Revenue", "Profit"],
            use_container_width=True
        )

    else:

        st.info("No valid dates available for yearly analysis.")

else:

    st.info("No sales records available for yearly analysis.")


# =====================================
# PRODUCT PERFORMANCE
# =====================================

st.divider()
st.subheader("🏆 Product Performance")

if not filtered_df.empty:

    product_report = (
        filtered_df.groupby("product")
        .agg(
            Quantity_Sold=("quantity", "sum"),
            Revenue=("sales", "sum"),
            Profit=("profit", "sum")
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    st.dataframe(
        product_report,
        use_container_width=True,
        hide_index=True
    )

    st.bar_chart(
        product_report,
        x="product",
        y="Profit"
    )

else:
    st.info("No product data available.")


# =====================================
# REGION PERFORMANCE
# =====================================

st.divider()
st.subheader("🌍 Region Performance")

if not filtered_df.empty:

    region_report = (
        filtered_df.groupby("region")
        .agg(
            Revenue=("sales", "sum"),
            Profit=("profit", "sum"),
            Orders=("order_id", "nunique")
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    st.dataframe(
        region_report,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No region data available.")


# =====================================
# ADVANCED BUSINESS INSIGHTS
# =====================================

st.divider()
st.subheader("💡 Advanced Business Insights")

if not filtered_df.empty:

    insight_col1, insight_col2 = st.columns(2)

    # 1. Top Revenue Product
    with insight_col1:

        product_data = (
            filtered_df.groupby("product")["sales"]
            .sum()
            .sort_values(ascending=False)
        )

        if not product_data.empty:

            best_product = product_data.index[0]
            best_product_revenue = product_data.iloc[0]

            st.metric(
                "🏆 Top Revenue Product",
                best_product
            )

            st.caption(
                f"Revenue generated: ₹{best_product_revenue:,.2f}"
            )

    # 2. Top Revenue Region
    with insight_col2:

        region_data = (
            filtered_df.groupby("region")["sales"]
            .sum()
            .sort_values(ascending=False)
        )

        if not region_data.empty:

            best_region = region_data.index[0]
            best_region_revenue = region_data.iloc[0]

            st.metric(
                "🌍 Top Revenue Region",
                best_region
            )

            st.caption(
                f"Revenue generated: ₹{best_region_revenue:,.2f}"
            )

    insight_col3, insight_col4 = st.columns(2)

    # 3. Top Category
    with insight_col3:

        category_data = (
            filtered_df.groupby("category")["sales"]
            .sum()
            .sort_values(ascending=False)
        )

        if not category_data.empty:

            best_category = category_data.index[0]

            st.metric(
                "📦 Top Category",
                best_category
            )

            st.caption(
                f"Revenue generated: ₹{category_data.iloc[0]:,.2f}"
            )

    # 4. Popular Payment Method
    with insight_col4:

        payment_data = (
            filtered_df["payment_method"]
            .dropna()
            .value_counts()
        )

        if not payment_data.empty:

            popular_payment = payment_data.index[0]

            st.metric(
                "💳 Popular Payment Method",
                popular_payment
            )

            st.caption(
                f"Transactions: {payment_data.iloc[0]:,}"
            )

    # 5. Highest Revenue Customer Segment
    segment_data = (
        filtered_df.groupby("customer_segment")["sales"]
        .sum()
        .sort_values(ascending=False)
    )

    if not segment_data.empty:

        best_segment = segment_data.index[0]

        st.info(
            f"**Customer Insight:** {best_segment} customers "
            f"generated the highest revenue of "
            f"₹{segment_data.iloc[0]:,.2f}."
        )

else:

    st.info(
        "No sales records available to generate business insights."
    )


# =====================================
# TOP 5 PRODUCTS AND REGIONS
# =====================================

st.divider()
st.subheader("🏅 Top 5 Business Performers")

if not filtered_df.empty:

    rank_col1, rank_col2 = st.columns(2)

    # Top 5 Products
    with rank_col1:

        st.markdown("#### 🏆 Top 5 Products")

        top_products = (
            filtered_df.groupby("product")["sales"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )

        top_products.index = range(1, len(top_products) + 1)

        st.dataframe(
            top_products,
            use_container_width=True
        )

    # Top 5 Regions
    with rank_col2:

        st.markdown("#### 🌍 Top 5 Regions")

        top_regions = (
            filtered_df.groupby("region")["sales"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )

        top_regions.index = range(1, len(top_regions) + 1)

        st.dataframe(
            top_regions,
            use_container_width=True
        )

else:

    st.info("No sales data available for rankings.")


# =====================================
# AUTOMATIC SALES PERFORMANCE ANALYSIS
# =====================================

st.divider()
st.subheader("🧠 Sales Performance Analysis")

if not filtered_df.empty:

    total_revenue = filtered_df["sales"].sum()
    total_profit = filtered_df["profit"].sum()
    total_orders = filtered_df["order_id"].nunique()

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0 else 0
    )

    average_profit_per_order = (
        total_profit / total_orders
        if total_orders > 0 else 0
    )

    profit_margin = (
        (total_profit / total_revenue) * 100
        if total_revenue > 0 else 0
    )

    # Performance metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Order Value",
        f"₹{average_order_value:,.2f}"
    )

    col2.metric(
        "Average Profit Per Order",
        f"₹{average_profit_per_order:,.2f}"
    )

    col3.metric(
        "Profit Margin",
        f"{profit_margin:.2f}%"
    )

    st.markdown("### 📋 Business Recommendations")

    # Profitability analysis
    if profit_margin >= 20:

        st.success(
            "Strong profitability: Your current profit margin "
            "is 20% or higher."
        )

    elif profit_margin > 0:

        st.warning(
            "Profitability can improve: Review operating costs "
            "and product pricing."
        )

    else:

        st.error(
            "Your business is currently making no profit or "
            "recording a loss. Review costs and pricing."
        )

    # Best performing region
    region_performance = (
        filtered_df.groupby("region")["sales"]
        .sum()
        .sort_values(ascending=False)
    )

    if not region_performance.empty:

        top_region = region_performance.index[0]

        st.info(
            f"🌍 Focus on your {top_region} region, "
            "which currently generates the highest revenue "
            "in the selected data."
        )

    # Average order value recommendation
    if average_order_value > 0:

        st.info(
            f"💡 Average order value is ₹{average_order_value:,.2f}. "
            "Consider product bundles and related-product offers "
            "to encourage larger purchases."
        )

else:

    st.info(
        "Add sales records to generate performance analysis."
    )


# =====================================
# PAYMENT & CUSTOMER ANALYTICS
# =====================================

st.divider()
st.subheader("📊 Payment & Customer Analytics")

if not filtered_df.empty:

    chart_col1, chart_col2 = st.columns(2)

    # Payment Method Distribution
    with chart_col1:

        st.markdown("#### 💳 Payment Method Distribution")

        payment_chart = (
            filtered_df.groupby("payment_method")
            .agg(Transactions=("order_id", "nunique"))
            .reset_index()
        )

        payment_chart = payment_chart.dropna(
            subset=["payment_method"]
        )

        if not payment_chart.empty:

            st.bar_chart(
                payment_chart,
                x="payment_method",
                y="Transactions"
            )

        else:
            st.info("No payment method data available.")

    # Customer Segment Revenue
    with chart_col2:

        st.markdown("#### 👥 Customer Segment Revenue")

        segment_chart = (
            filtered_df.groupby("customer_segment")
            .agg(Revenue=("sales", "sum"))
            .reset_index()
        )

        segment_chart = segment_chart.dropna(
            subset=["customer_segment"]
        )

        if not segment_chart.empty:

            st.bar_chart(
                segment_chart,
                x="customer_segment",
                y="Revenue"
            )

        else:
            st.info("No customer segment data available.")

else:

    st.info("No sales records available for analytics.")


# =====================================
# EXPORT REPORTS
# =====================================

st.divider()
st.subheader("📥 Download Reports")

st.write(
    "Download the currently filtered sales records."
)

if not filtered_df.empty:

    export_df = filtered_df.copy()

    export_df["order_date"] = (
        export_df["order_date"].dt.strftime("%Y-%m-%d")
    )

    # CSV export

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    # Excel export

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        export_df.to_excel(
            writer,
            index=False,
            sheet_name="Sales Report"
        )

        if "monthly_report" in locals():
            monthly_report.to_excel(
                writer,
                index=False,
                sheet_name="Monthly Summary"
            )

        if "product_report" in locals():
            product_report.to_excel(
                writer,
                index=False,
                sheet_name="Product Performance"
            )

        if "region_report" in locals():
            region_report.to_excel(
                writer,
                index=False,
                sheet_name="Region Performance"
            )
            if "yearly_report" in locals():
             yearly_report.to_excel(
        writer,
        index=False,
        sheet_name="Yearly Summary"
    )

    download_col1, download_col2 = st.columns(2)

    with download_col1:

        st.download_button(
            "⬇️ Download CSV Report",
            data=csv_data,
            file_name="sales_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    with download_col2:

        st.download_button(
            "⬇️ Download Excel Report",
            data=excel_buffer.getvalue(),
            file_name="sales_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

else:

    st.warning("There are no records to export.")


st.caption("SalesPulse Analytics | Reports & Analytics")
