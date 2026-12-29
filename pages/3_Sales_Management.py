

import streamlit as st
import pandas as pd
from io import BytesIO
from xml.sax.saxutils import escape

from db import get_connection
from utils.style import apply_styles


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesPulse | Sales Management",
    page_icon="📋",
    layout="wide"
)

apply_styles()


# =====================================
# LOGIN CHECK
# =====================================

if not st.session_state.get("logged_in", False):
    st.error("Please log in first.")
    st.stop()

user_role = st.session_state.get("user_role", "employee")


# =====================================
# CUSTOM STYLING
# =====================================

st.html("""
<style>
.stApp {
    background: #080e19;
}

[data-testid="stMetric"] {
    background: #111c2e;
    border: 1px solid #293c57;
    padding: 18px;
    border-radius: 12px;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox div[data-baseweb="select"] {
    background-color: #111c2e;
    color: white;
}

h1, h2, h3 {
    color: #ffffff;
}
</style>
""")


# =====================================
# DATABASE HELPER
# =====================================

def read_data(query, params=None):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(query, params or ())
            records = cursor.fetchall()

        return pd.DataFrame(records)

    finally:
        connection.close()


# =====================================
# LOAD CUSTOMERS
# =====================================

customers_df = read_data(
    """
    SELECT id, customer_name
    FROM customers
    ORDER BY customer_name
    """
)

customer_options = {
    "No Customer Selected": None
}

for _, customer in customers_df.iterrows():
    customer_options[
        f"{customer['customer_name']} (ID: {customer['id']})"
    ] = int(customer["id"])


# =====================================
# DATABASE FUNCTIONS
# =====================================

def load_sales():
    return read_data(
        "SELECT * FROM sales ORDER BY order_date DESC"
    )


def add_sale(data):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO sales (
                order_id, order_date, product, category, region,
                quantity, unit_price, discount, sales, cost, profit,
                customer_segment, payment_method, customer_id
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s
            )
            """,
            data
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def update_sale(sale_id, data):
    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE sales
            SET order_id = %s,
                order_date = %s,
                product = %s,
                category = %s,
                region = %s,
                quantity = %s,
                unit_price = %s,
                discount = %s,
                sales = %s,
                cost = %s,
                profit = %s,
                customer_segment = %s,
                payment_method = %s,
                customer_id = %s
            WHERE id = %s
            """,
            (*data, sale_id)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_sale(sale_id):
    connection = get_connection()

    try:
        connection.execute(
            "DELETE FROM sales WHERE id = %s",
            (sale_id,)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def order_id_exists(order_id, exclude_id=None):
    connection = get_connection()

    try:
        if exclude_id is None:
            result = connection.execute(
                """
                SELECT id FROM sales
                WHERE order_id = %s
                LIMIT 1
                """,
                (order_id,)
            ).fetchone()

        else:
            result = connection.execute(
                """
                SELECT id FROM sales
                WHERE order_id = %s AND id != %s
                LIMIT 1
                """,
                (order_id, exclude_id)
            ).fetchone()

        return result is not None

    finally:
        connection.close()


# =====================================
# HEADER
# =====================================

st.title("📋 Sales Management")

st.write(
    "Manage, search, filter, add, edit and delete your sales transactions."
)

st.divider()


# =====================================
# LOAD SALES
# =====================================

df = load_sales()


# =====================================
# SUMMARY
# =====================================

total_records = len(df)

total_revenue = df["sales"].sum() if not df.empty else 0

total_profit = df["profit"].sum() if not df.empty else 0

c1, c2, c3 = st.columns(3)

c1.metric("Total Transactions", f"{total_records:,}")
c2.metric("Total Revenue", f"₹{total_revenue:,.2f}")
c3.metric("Total Profit", f"₹{total_profit:,.2f}")

st.divider()


# =====================================
# ADD NEW SALE
# =====================================

st.subheader("➕ Add New Sales Transaction")

with st.expander("Open form to add a sale"):

    with st.form("add_sale_form"):

        col1, col2 = st.columns(2)

        with col1:

            order_id = st.text_input("Order ID")

            order_date = st.date_input("Order Date")

            product = st.text_input("Product Name")

            category = st.text_input("Category")

            region = st.text_input("Region")

            quantity = st.number_input(
                "Quantity",
                min_value=0.01,
                value=1.0
            )

        with col2:

            unit_price = st.number_input(
                "Unit Price (₹)",
                min_value=0.0,
                value=100.0
            )

            discount = st.number_input(
                "Discount (₹)",
                min_value=0.0,
                value=0.0
            )

            cost = st.number_input(
                "Total Cost (₹)",
                min_value=0.0,
                value=50.0
            )

            customer_segment = st.selectbox(
                "Customer Segment",
                ["Individual", "Corporate", "Small Business", "Other"]
            )

            payment_method = st.selectbox(
                "Payment Method",
                ["Cash", "Card", "UPI", "Net Banking", "Other"]
            )

            selected_customer = st.selectbox(
                "Select Customer",
                list(customer_options.keys()),
                key="add_sale_customer"
            )

            customer_id = customer_options[selected_customer]

        submitted = st.form_submit_button(
            "Save Sales Transaction",
            use_container_width=True
        )

        if submitted:

            if not all([
                order_id.strip(),
                product.strip(),
                category.strip(),
                region.strip()
            ]):

                st.error("Please fill all required fields.")

            elif discount > quantity * unit_price:

                st.error(
                    "Discount cannot be greater than the total selling amount."
                )

            else:

                sales_amount = quantity * unit_price - discount

                profit_amount = sales_amount - cost

                try:

                    if order_id_exists(order_id.strip()):

                        st.error("This Order ID already exists.")

                    else:

                        add_sale((
                            order_id.strip(),
                            str(order_date),
                            product.strip(),
                            category.strip(),
                            region.strip(),
                            quantity,
                            unit_price,
                            discount,
                            sales_amount,
                            cost,
                            profit_amount,
                            customer_segment,
                            payment_method,
                            customer_id
                        ))

                        st.success(
                            "Sales transaction added successfully!"
                        )

                        st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to save transaction: {error}"
                    )


# =====================================
# SEARCH AND ADVANCED FILTERS
# =====================================

st.divider()

st.subheader("🔎 Search and Filter Transactions")

df = load_sales()

if not df.empty:

    df["parsed_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    valid_dates = df["parsed_date"].dropna()

    search_text = st.text_input(
        "Search Order ID or Product",
        placeholder="Enter order ID or product name"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        regions = ["All Regions"] + sorted(
            df["region"].dropna().astype(str).unique().tolist()
        )

        selected_region = st.selectbox("Region", regions)

    with col2:

        categories = ["All Categories"] + sorted(
            df["category"].dropna().astype(str).unique().tolist()
        )

        selected_category = st.selectbox("Category", categories)

    with col3:

        payment_methods = ["All Payment Methods"] + sorted(
            df["payment_method"].dropna().astype(str).unique().tolist()
        )

        selected_payment = st.selectbox(
            "Payment Method",
            payment_methods
        )

    with col4:

        products = ["All Products"] + sorted(
            df["product"].dropna().astype(str).unique().tolist()
        )

        selected_product = st.selectbox("Product", products)

    st.write("**Filter by Order Date**")

    if not valid_dates.empty:

        date_col1, date_col2 = st.columns(2)

        with date_col1:

            start_date = st.date_input(
                "Start Date",
                value=valid_dates.min().date(),
                min_value=valid_dates.min().date(),
                max_value=valid_dates.max().date(),
                key="sales_start_date"
            )

        with date_col2:

            end_date = st.date_input(
                "End Date",
                value=valid_dates.max().date(),
                min_value=valid_dates.min().date(),
                max_value=valid_dates.max().date(),
                key="sales_end_date"
            )

    else:

        start_date = None
        end_date = None

        st.info(
            "No valid order dates are available for date filtering."
        )

    filtered_df = df.copy()

    if search_text.strip():

        search_mask = (
            filtered_df["order_id"].astype(str).str.contains(
                search_text,
                case=False,
                na=False
            )
            |
            filtered_df["product"].astype(str).str.contains(
                search_text,
                case=False,
                na=False
            )
        )

        filtered_df = filtered_df[search_mask]

    if selected_region != "All Regions":

        filtered_df = filtered_df[
            filtered_df["region"] == selected_region
        ]

    if selected_category != "All Categories":

        filtered_df = filtered_df[
            filtered_df["category"] == selected_category
        ]

    if selected_payment != "All Payment Methods":

        filtered_df = filtered_df[
            filtered_df["payment_method"] == selected_payment
        ]

    if selected_product != "All Products":

        filtered_df = filtered_df[
            filtered_df["product"] == selected_product
        ]

    if start_date is not None and end_date is not None:

        if start_date > end_date:

            st.error("Start Date cannot be later than End Date.")

            filtered_df = filtered_df.iloc[0:0]

        else:

            filtered_df = filtered_df[
                filtered_df["parsed_date"].dt.date.between(
                    start_date,
                    end_date
                )
            ]

    st.divider()

    st.subheader("📊 Filtered Results")

    result_col1, result_col2, result_col3 = st.columns(3)

    result_col1.metric(
        "Matching Transactions",
        f"{len(filtered_df):,}"
    )

    result_col2.metric(
        "Filtered Revenue",
        f"₹{filtered_df['sales'].sum():,.2f}"
    )

    result_col3.metric(
        "Filtered Profit",
        f"₹{filtered_df['profit'].sum():,.2f}"
    )

    display_columns = [
        "id", "order_id", "order_date", "product",
        "category", "region", "quantity", "sales",
        "profit", "payment_method"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    export_df = filtered_df.drop(
        columns=["parsed_date"],
        errors="ignore"
    )

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Sales as CSV",
        data=csv_data,
        file_name="salespulse_filtered_report.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    filtered_df = df

    st.info(
        "No sales records available. Add your first transaction above."
    )


# =====================================
# ORDER DETAILS VIEW
# =====================================

st.divider()

st.subheader("📄 Order Details")

if not df.empty:

    order_options = {
        f"{row['order_id']} - {row['product']}": int(row["id"])
        for _, row in df.iterrows()
    }

    selected_order_label = st.selectbox(
        "Select an Order to View Details",
        list(order_options.keys()),
        key="order_details_selection"
    )

    selected_order_id = order_options[selected_order_label]

    order = df[df["id"] == selected_order_id].iloc[0]

    customer_name = "Not Linked"

    if pd.notna(order.get("customer_id")):

        matched_customer = customers_df[
            customers_df["id"] == int(order["customer_id"])
        ]

        if not matched_customer.empty:

            customer_name = matched_customer.iloc[0]["customer_name"]

    st.markdown("### 🧾 Order Information")

    col1, col2, col3 = st.columns(3)

    col1.metric("Order ID", str(order["order_id"]))
    col2.metric("Order Date", str(order["order_date"]))
    col3.metric("Product", str(order["product"]))

    st.divider()

    st.markdown("### 💰 Financial Details")

    col1, col2, col3 = st.columns(3)

    col1.metric("Quantity", f"{order['quantity']:,.2f}")
    col2.metric("Unit Price", f"₹{order['unit_price']:,.2f}")
    col3.metric("Discount", f"₹{order['discount']:,.2f}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Revenue", f"₹{order['sales']:,.2f}")
    col2.metric("Total Cost", f"₹{order['cost']:,.2f}")
    col3.metric("Total Profit", f"₹{order['profit']:,.2f}")

    st.divider()

    st.markdown("### 👤 Customer and Delivery Details")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Customer Name:**", customer_name)
        st.write("**Category:**", order["category"])
        st.write("**Region:**", order["region"])

    with col2:

        st.write("**Customer Segment:**", order["customer_segment"])
        st.write("**Payment Method:**", order["payment_method"])

else:

    st.info("No orders available to display.")


# =====================================
# SALES INVOICE GENERATOR
# =====================================

st.divider()

st.subheader("🧾 Sales Invoice Generator")

if not df.empty:

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )
    from reportlab.lib.units import mm

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    invoice_options = {
        f"{row['order_id']} - {row['product']}": int(row["id"])
        for _, row in df.iterrows()
    }

    selected_invoice = st.selectbox(
        "Select Order for Invoice",
        list(invoice_options.keys()),
        key="invoice_order_selection"
    )

    invoice_id = invoice_options[selected_invoice]

    invoice = df[df["id"] == invoice_id].iloc[0]

    invoice_customer = "Not Linked"

    if pd.notna(invoice.get("customer_id")):

        matched_customer = customers_df[
            customers_df["id"] == int(invoice["customer_id"])
        ]

        if not matched_customer.empty:

            invoice_customer = matched_customer.iloc[0]["customer_name"]

    st.write("### Invoice Preview")

    st.write("**Invoice Number:**", f"INV-{invoice['order_id']}")
    st.write("**Order Date:**", str(invoice["order_date"]))
    st.write("**Customer:**", invoice_customer)
    st.write("**Product:**", invoice["product"])
    st.write("**Region:**", invoice["region"])

    st.write(
        f"**Total Amount:** ₹{float(invoice['sales']):,.2f}"
    )

    # =====================================
    # CREATE PDF IN MEMORY
    # =====================================

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        fontSize=24,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "InvoiceHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=8
    )

    story = []

    story.append(
        Paragraph("SALESPULSE", title_style)
    )

    story.append(
        Paragraph("SALES INVOICE", heading_style)
    )

    story.append(Spacer(1, 10))

    invoice_information = [
        ["Invoice Number", f"INV-{escape(str(invoice['order_id']))}"],
        ["Order ID", escape(str(invoice["order_id"]))],
        ["Order Date", escape(str(invoice["order_date"]))],
        ["Customer Name", escape(str(invoice_customer))],
        ["Product", escape(str(invoice["product"]))]
    ]

    info_table = Table(
        invoice_information,
        colWidths=[55 * mm, 105 * mm]
    )

    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF7")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#172B4D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(info_table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Transaction Details", heading_style)
    )

    transaction_data = [
        ["Description", "Quantity", "Unit Price", "Amount"],
        [
            escape(str(invoice["product"])),
            f"{float(invoice['quantity']):,.2f}",
            f"Rs. {float(invoice['unit_price']):,.2f}",
            f"Rs. {float(invoice['quantity']) * float(invoice['unit_price']):,.2f}"
        ],
        [
            "Discount",
            "",
            "",
            f"- Rs. {float(invoice['discount']):,.2f}"
        ],
        [
            "Total Amount",
            "",
            "",
            f"Rs. {float(invoice['sales']):,.2f}"
        ]
    ]

    transaction_table = Table(
        transaction_data,
        colWidths=[65 * mm, 25 * mm, 35 * mm, 35 * mm]
    )

    transaction_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E8EEF7")),
        ("TEXTCOLOR", (0, -1), (-1, -1), colors.HexColor("#17365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold")
    ]))

    story.append(transaction_table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Additional Information", heading_style)
    )

    additional_information = [
        ["Category", escape(str(invoice["category"]))],
        ["Region", escape(str(invoice["region"]))],
        ["Customer Segment", escape(str(invoice["customer_segment"]))],
        ["Payment Method", escape(str(invoice["payment_method"]))],
        ["Total Cost", f"Rs. {float(invoice['cost']):,.2f}"],
        ["Profit", f"Rs. {float(invoice['profit']):,.2f}"]
    ]

    additional_table = Table(
        additional_information,
        colWidths=[55 * mm, 105 * mm]
    )

    additional_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF7")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(additional_table)

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "Thank you for your business!",
            ParagraphStyle(
                "Footer",
                parent=styles["Normal"],
                alignment=TA_CENTER,
                textColor=colors.HexColor("#17365D"),
                fontSize=12
            )
        )
    )

    document.build(story)

    pdf_buffer.seek(0)

    st.download_button(
        label="⬇️ Download Sales Invoice (PDF)",
        data=pdf_buffer.getvalue(),
        file_name=f"Invoice_{invoice['order_id']}.pdf",
        mime="application/pdf",
        use_container_width=True
    )

else:

    st.info(
        "No sales transactions available for invoice generation."
    )


# =====================================
# EDIT TRANSACTION
# =====================================

st.divider()

st.subheader("✏️ Edit Sales Transaction")

if not df.empty:

    sale_options = {
        f"{row['order_id']} - {row['product']} (ID: {row['id']})": int(row["id"])
        for _, row in df.iterrows()
    }

    selected_sale_label = st.selectbox(
        "Select a transaction to edit",
        list(sale_options.keys()),
        key="edit_sale_selection"
    )

    selected_sale_id = sale_options[selected_sale_label]

    selected_sale = df[
        df["id"] == selected_sale_id
    ].iloc[0]

    with st.expander("Edit selected transaction"):

        with st.form("edit_sale_form"):

            col1, col2 = st.columns(2)

            with col1:

                edit_order_id = st.text_input(
                    "Order ID",
                    value=str(selected_sale["order_id"])
                )

                edit_date = st.date_input(
                    "Order Date",
                    value=pd.to_datetime(
                        selected_sale["order_date"]
                    ).date()
                )

                edit_product = st.text_input(
                    "Product",
                    value=str(selected_sale["product"])
                )

                edit_category = st.text_input(
                    "Category",
                    value=str(selected_sale["category"])
                )

                edit_region = st.text_input(
                    "Region",
                    value=str(selected_sale["region"])
                )

                edit_quantity = st.number_input(
                    "Quantity",
                    min_value=0.01,
                    value=float(selected_sale["quantity"])
                )

            with col2:

                edit_unit_price = st.number_input(
                    "Unit Price",
                    min_value=0.0,
                    value=float(selected_sale["unit_price"])
                )

                edit_discount = st.number_input(
                    "Discount",
                    min_value=0.0,
                    value=float(selected_sale["discount"] or 0)
                )

                edit_cost = st.number_input(
                    "Total Cost",
                    min_value=0.0,
                    value=float(selected_sale["cost"])
                )

                segment_options = [
                    "Individual",
                    "Corporate",
                    "Small Business",
                    "Other"
                ]

                current_segment = str(
                    selected_sale["customer_segment"] or "Other"
                )

                if current_segment not in segment_options:
                    segment_options.append(current_segment)

                edit_segment = st.selectbox(
                    "Customer Segment",
                    segment_options,
                    index=segment_options.index(current_segment)
                )

                payment_options = [
                    "Cash",
                    "Card",
                    "UPI",
                    "Net Banking",
                    "Other"
                ]

                current_payment = str(
                    selected_sale["payment_method"] or "Other"
                )

                if current_payment not in payment_options:
                    payment_options.append(current_payment)

                edit_payment = st.selectbox(
                    "Payment Method",
                    payment_options,
                    index=payment_options.index(current_payment)
                )

                current_customer_id = selected_sale.get("customer_id")

                if pd.isna(current_customer_id):
                    current_customer_id = None
                else:
                    current_customer_id = int(current_customer_id)

                selected_customer_label = "No Customer Selected"

                for label, cid in customer_options.items():

                    if cid == current_customer_id:
                        selected_customer_label = label
                        break

                edit_customer = st.selectbox(
                    "Select Customer",
                    list(customer_options.keys()),
                    index=list(customer_options.keys()).index(
                        selected_customer_label
                    ),
                    key="edit_sale_customer"
                )

                edit_customer_id = customer_options[edit_customer]

            update_button = st.form_submit_button(
                "Update Transaction",
                use_container_width=True
            )

            if update_button:

                if not all([
                    edit_order_id.strip(),
                    edit_product.strip(),
                    edit_category.strip(),
                    edit_region.strip()
                ]):

                    st.error("Please fill all required fields.")

                elif edit_discount > edit_quantity * edit_unit_price:

                    st.error(
                        "Discount cannot be greater than the total selling amount."
                    )

                else:

                    new_sales = (
                        edit_quantity * edit_unit_price - edit_discount
                    )

                    new_profit = new_sales - edit_cost

                    try:

                        if order_id_exists(
                            edit_order_id.strip(),
                            selected_sale_id
                        ):

                            st.error(
                                "Another transaction already uses this Order ID."
                            )

                        else:

                            update_sale(
                                selected_sale_id,
                                (
                                    edit_order_id.strip(),
                                    str(edit_date),
                                    edit_product.strip(),
                                    edit_category.strip(),
                                    edit_region.strip(),
                                    edit_quantity,
                                    edit_unit_price,
                                    edit_discount,
                                    new_sales,
                                    edit_cost,
                                    new_profit,
                                    edit_segment,
                                    edit_payment,
                                    edit_customer_id
                                )
                            )

                            st.success(
                                "Transaction updated successfully!"
                            )

                            st.rerun()

                    except Exception as error:

                        st.error(
                            f"Unable to update transaction: {error}"
                        )


# =====================================
# DELETE TRANSACTION - ADMIN ONLY
# =====================================

st.divider()

st.subheader("🗑️ Delete Sales Transaction")

if user_role == "admin" and not df.empty:

    delete_options = {
        f"{row['order_id']} - {row['product']} (ID: {row['id']})": int(row["id"])
        for _, row in df.iterrows()
    }

    delete_label = st.selectbox(
        "Select a transaction to delete",
        list(delete_options.keys()),
        key="delete_sale_selection"
    )

    delete_id = delete_options[delete_label]

    confirm_delete = st.checkbox(
        "I confirm that I want to permanently delete this transaction."
    )

    if st.button(
        "Delete Selected Transaction",
        type="primary",
        disabled=not confirm_delete
    ):

        try:

            delete_sale(delete_id)

            st.success("Transaction deleted successfully!")

            st.rerun()

        except Exception as error:

            st.error(f"Unable to delete transaction: {error}")

elif user_role != "admin":

    st.info(
        "Only administrators can delete sales transactions."
    )

else:

    st.info("No transactions available to delete.")


st.caption("SalesPulse Analytics | Sales Management")

