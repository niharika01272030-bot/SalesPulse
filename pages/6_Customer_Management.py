

import streamlit as st
import pandas as pd

from db import get_connection
from utils.style import apply_styles


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesPulse | Customer Management",
    page_icon="👥",
    layout="wide"
)

apply_styles()


# =====================================
# LOGIN CHECK
# =====================================

if not st.session_state.get("logged_in"):
    st.warning("Please login to access Customer Management.")
    st.stop()

user_role = st.session_state.get("user_role", "employee")


# =====================================
# PAGE TITLE
# =====================================

st.title("👥 Customer Management")
st.write("Manage your customer information in one place.")

st.divider()


# =====================================
# DATABASE FUNCTIONS
# =====================================

def load_customers():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM customers ORDER BY id DESC"
            )
            records = cursor.fetchall()

        return pd.DataFrame(records)

    finally:
        conn.close()


def add_customer(name, email, phone, address):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO customers
                (customer_name, email, phone, address)
                VALUES (%s, %s, %s, %s)
            """, (name, email, phone, address))

        conn.commit()

    finally:
        conn.close()


def update_customer(customer_id, name, email, phone, address):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE customers
                SET customer_name = %s,
                    email = %s,
                    phone = %s,
                    address = %s
                WHERE id = %s
            """, (name, email, phone, address, customer_id))

        conn.commit()

    finally:
        conn.close()


def delete_customer(customer_id):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM customers WHERE id = %s",
                (customer_id,)
            )

        conn.commit()

    finally:
        conn.close()


# =====================================
# CUSTOMER SUMMARY
# =====================================

customers = load_customers()

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Customers", len(customers))

with col2:
    email_count = (
        customers["email"].fillna("").astype(str).str.strip().ne("").sum()
        if not customers.empty else 0
    )

    st.metric("Customers With Email", email_count)

st.divider()


# =====================================
# ADD CUSTOMER
# =====================================

st.subheader("➕ Add New Customer")

with st.form("add_customer_form"):

    name = st.text_input("Customer Name")
    email = st.text_input("Email Address")
    phone = st.text_input("Phone Number")
    address = st.text_area("Address")

    submitted = st.form_submit_button("Add Customer")

    if submitted:

        if not name.strip():
            st.error("Customer name is required.")

        else:
            add_customer(
                name.strip(),
                email.strip(),
                phone.strip(),
                address.strip()
            )

            st.success("Customer added successfully!")
            st.rerun()


st.divider()


# =====================================
# SEARCH AND VIEW CUSTOMERS
# =====================================

st.subheader("🔍 Search Customers")

search = st.text_input(
    "Search by customer name or email",
    placeholder="Enter customer name or email..."
)

customers = load_customers()

if not customers.empty and search.strip():

    customers = customers[
        customers["customer_name"].fillna("").astype(str).str.contains(
            search, case=False, na=False
        )
        |
        customers["email"].fillna("").astype(str).str.contains(
            search, case=False, na=False
        )
    ]

st.write(f"Showing {len(customers)} customer(s)")

st.dataframe(
    customers,
    use_container_width=True,
    hide_index=True
)


st.divider()


# =====================================
# EDIT CUSTOMER
# =====================================

st.subheader("✏️ Edit Customer")

all_customers = load_customers()

if not all_customers.empty:

    customer_options = {
        f"{row['customer_name']} (ID: {row['id']})": row["id"]
        for _, row in all_customers.iterrows()
    }

    selected_customer = st.selectbox(
        "Select Customer",
        options=list(customer_options.keys()),
        key="edit_customer_selection"
    )

    customer_id = customer_options[selected_customer]

    customer = all_customers[
        all_customers["id"] == customer_id
    ].iloc[0]

    with st.form("edit_customer_form"):

        edit_name = st.text_input(
            "Customer Name",
            value=customer["customer_name"] or ""
        )

        edit_email = st.text_input(
            "Email Address",
            value=customer["email"] or ""
        )

        edit_phone = st.text_input(
            "Phone Number",
            value=customer["phone"] or ""
        )

        edit_address = st.text_area(
            "Address",
            value=customer["address"] or ""
        )

        update_button = st.form_submit_button("Update Customer")

        if update_button:

            if not edit_name.strip():
                st.error("Customer name is required.")

            else:
                update_customer(
                    customer_id,
                    edit_name.strip(),
                    edit_email.strip(),
                    edit_phone.strip(),
                    edit_address.strip()
                )

                st.success("Customer updated successfully!")
                st.rerun()

else:
    st.info("No customers available to edit.")


# =====================================
# DELETE CUSTOMER - ADMIN ONLY
# =====================================

if user_role == "admin":

    st.divider()
    st.subheader("🗑️ Delete Customer")

    delete_customers = load_customers()

    if not delete_customers.empty:

        delete_options = {
            f"{row['customer_name']} (ID: {row['id']})": row["id"]
            for _, row in delete_customers.iterrows()
        }

        selected_delete = st.selectbox(
            "Select Customer to Delete",
            options=list(delete_options.keys()),
            key="delete_customer_selection"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this customer."
        )

        if st.button("Delete Customer", type="primary"):

            if confirm_delete:

                delete_customer(delete_options[selected_delete])

                st.success("Customer deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

else:
    st.info("Only administrators can delete customers.")

