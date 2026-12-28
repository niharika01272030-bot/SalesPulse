
import streamlit as st
import pandas as pd

from db import get_connection
from auth import hash_password
from utils.style import apply_styles


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SalesPulse | User Management",
    page_icon="👥",
    layout="wide"
)

apply_styles()


# =====================================
# ADMIN ACCESS CHECK
# =====================================

if not st.session_state.get("logged_in", False):
    st.error("Please log in first.")
    st.stop()

if st.session_state.get("user_role") != "admin":
    st.error("Access denied. Only administrators can manage users.")
    st.stop()

current_user_id = st.session_state.get("user_id")


# =====================================
# DATABASE FUNCTIONS
# =====================================

def load_users():

    connection = get_connection()

    try:
        return pd.read_sql_query(
            """
            SELECT id, name, email, role, is_active, created_at
            FROM users
            ORDER BY id
            """,
            connection
        )

    finally:
        connection.close()


def create_user(name, email, password, role):

    connection = get_connection()

    try:

        existing = connection.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            return False, "An account with this email already exists."

        connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, hash_password(password), role)
        )

        connection.commit()

        return True, "User account created successfully!"

    finally:
        connection.close()


def update_user_role(user_id, new_role):

    connection = get_connection()

    try:

        target = connection.execute(
            "SELECT role, is_active FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not target:
            return False, "User not found."

        if target["role"] == "admin" and target["is_active"] == 1 and new_role != "admin":

            active_admins = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM users
                WHERE role = 'admin' AND is_active = 1
                """
            ).fetchone()["total"]

            if active_admins <= 1:
                return False, "You cannot remove the last active administrator."

        connection.execute(
            "UPDATE users SET role = ? WHERE id = ?",
            (new_role, user_id)
        )

        connection.commit()

        return True, "User role updated successfully."

    finally:
        connection.close()


def update_user_status(user_id, new_status):

    connection = get_connection()

    try:

        target = connection.execute(
            "SELECT role, is_active FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not target:
            return False, "User not found."

        if user_id == current_user_id and new_status == 0:
            return False, "You cannot deactivate your own account."

        if target["role"] == "admin" and target["is_active"] == 1 and new_status == 0:

            active_admins = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM users
                WHERE role = 'admin' AND is_active = 1
                """
            ).fetchone()["total"]

            if active_admins <= 1:
                return False, "You cannot deactivate the last active administrator."

        connection.execute(
            "UPDATE users SET is_active = ? WHERE id = ?",
            (new_status, user_id)
        )

        connection.commit()

        return True, "Account status updated successfully."

    finally:
        connection.close()


# =====================================
# PAGE HEADER
# =====================================

st.title("👥 User Management")

st.write(
    "Create employee accounts and manage application access."
)

st.caption("Administrator control panel")

st.divider()


# =====================================
# USER SUMMARY
# =====================================

users_df = load_users()

total_users = len(users_df)

active_users = (
    int(users_df["is_active"].sum())
    if not users_df.empty else 0
)

admin_users = (
    int((users_df["role"] == "admin").sum())
    if not users_df.empty else 0
)

col1, col2, col3 = st.columns(3)

col1.metric("Total Users", total_users)
col2.metric("Active Users", active_users)
col3.metric("Administrators", admin_users)


# =====================================
# CREATE USER
# =====================================

st.divider()

st.subheader("➕ Create New User")

with st.expander("Open Create User Form", expanded=True):

    with st.form("create_user_form"):

        col1, col2 = st.columns(2)

        with col1:

            new_name = st.text_input(
                "Full Name",
                placeholder="Enter employee name"
            )

            new_email = st.text_input(
                "Email Address",
                placeholder="Enter employee email"
            )

            new_role = st.selectbox(
                "Account Role",
                ["employee", "admin"]
            )

        with col2:

            new_password = st.text_input(
                "Password",
                type="password",
                placeholder="Minimum 8 characters"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter password"
            )

        create_button = st.form_submit_button(
            "Create User Account",
            use_container_width=True
        )

        if create_button:

            if not all([
                new_name.strip(),
                new_email.strip(),
                new_password,
                confirm_password
            ]):

                st.error("Please complete all fields.")

            elif "@" not in new_email or "." not in new_email.split("@")[-1]:

                st.error("Please enter a valid email address.")

            elif len(new_password) < 8:

                st.error("Password must contain at least 8 characters.")

            elif new_password != confirm_password:

                st.error("Passwords do not match.")

            else:

                try:

                    success, message = create_user(
                        new_name.strip(),
                        new_email.strip().lower(),
                        new_password,
                        new_role
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

                except Exception as error:
                    st.error(f"Unable to create user: {error}")


# =====================================
# REGISTERED USERS
# =====================================

st.divider()

st.subheader("📋 Registered Users")

users_df = load_users()

if not users_df.empty:

    display_users = users_df.copy()

    display_users["role"] = (
        display_users["role"].str.title()
    )

    display_users["is_active"] = (
        display_users["is_active"]
        .map({1: "Active", 0: "Inactive"})
    )

    display_users = display_users.rename(
        columns={
            "id": "User ID",
            "name": "Name",
            "email": "Email",
            "role": "Role",
            "is_active": "Status",
            "created_at": "Created At"
        }
    )

    st.dataframe(
        display_users,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No user accounts found.")


# =====================================
# MANAGE USER ROLE
# =====================================

st.divider()

st.subheader("🛡️ Manage User Role")

users_df = load_users()

if not users_df.empty:

    role_options = {
        f"{row['name']} ({row['email']})": int(row["id"])
        for _, row in users_df.iterrows()
    }

    selected_role_user = st.selectbox(
        "Select user",
        list(role_options.keys()),
        key="role_user"
    )

    role_user_id = role_options[selected_role_user]

    selected_role_record = users_df[
        users_df["id"] == role_user_id
    ].iloc[0]

    current_role = selected_role_record["role"]

    role_choices = ["employee", "admin"]

    selected_new_role = st.selectbox(
        "Choose new role",
        role_choices,
        index=role_choices.index(current_role),
        key="new_role"
    )

    if st.button("Update User Role"):

        if selected_new_role == current_role:

            st.info("The user already has this role.")

        else:

            success, message = update_user_role(
                role_user_id,
                selected_new_role
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


# =====================================
# ACTIVATE / DEACTIVATE USER
# =====================================

st.divider()

st.subheader("🔐 Manage Account Status")

users_df = load_users()

if not users_df.empty:

    status_options = {
        f"{row['name']} ({row['email']})": int(row["id"])
        for _, row in users_df.iterrows()
    }

    selected_status_user = st.selectbox(
        "Select account",
        list(status_options.keys()),
        key="status_user"
    )

    status_user_id = status_options[selected_status_user]

    selected_status_record = users_df[
        users_df["id"] == status_user_id
    ].iloc[0]

    current_status = int(selected_status_record["is_active"])

    if current_status == 1:
        st.write("Current status: 🟢 Active")
        new_status = 0
        status_button_label = "Deactivate Account"
    else:
        st.write("Current status: 🔴 Inactive")
        new_status = 1
        status_button_label = "Activate Account"

    if st.button(status_button_label):

        success, message = update_user_status(
            status_user_id,
            new_status
        )

        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)


st.caption("SalesPulse Analytics | User Management")
