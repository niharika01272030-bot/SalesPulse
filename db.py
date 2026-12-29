

import os
import streamlit as st
import psycopg
from psycopg.rows import dict_row


# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():
    """Connect to the Neon PostgreSQL database."""

    database_url = os.environ.get("DATABASE_URL")

    # Read DATABASE_URL from Streamlit secrets if not in environment
    if not database_url:
        try:
            database_url = st.secrets["DATABASE_URL"]
        except Exception:
            raise ValueError(
                "DATABASE_URL not found. Please configure it in Streamlit Secrets."
            )

    connection = psycopg.connect(
        database_url,
        row_factory=dict_row
    )

    return connection


# =====================================
# DATABASE INITIALIZATION
# =====================================

def initialize_database():
    """Create the required SalesPulse tables."""

    connection = get_connection()

    try:

        # USERS TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'employee',
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # CUSTOMERS TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id BIGSERIAL PRIMARY KEY,
                customer_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                address TEXT
            )
        """)

        # SALES TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id BIGSERIAL PRIMARY KEY,
                order_id TEXT NOT NULL,
                order_date TEXT NOT NULL,
                product TEXT NOT NULL,
                category TEXT NOT NULL,
                region TEXT NOT NULL,
                quantity DOUBLE PRECISION NOT NULL,
                unit_price DOUBLE PRECISION NOT NULL,
                discount DOUBLE PRECISION DEFAULT 0,
                sales DOUBLE PRECISION NOT NULL,
                cost DOUBLE PRECISION NOT NULL,
                profit DOUBLE PRECISION NOT NULL,
                customer_segment TEXT,
                payment_method TEXT,
                customer_id BIGINT REFERENCES customers(id)
                    ON DELETE SET NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# =====================================
# RUN DATABASE INITIALIZATION
# =====================================

if __name__ == "__main__":
    initialize_database()
    print("SalesPulse database initialized successfully!")

