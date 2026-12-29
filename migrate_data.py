
import sqlite3
from pathlib import Path

from db import get_connection


# Old SQLite database location
BASE_DIR = Path(__file__).parent
SQLITE_DB = BASE_DIR / "database" / "sales_management.db"


def migrate_data():
    print("Starting SalesPulse data migration...")

    if not SQLITE_DB.exists():
        print("Old SQLite database not found.")
        return

    old_db = sqlite3.connect(SQLITE_DB)
    old_db.row_factory = sqlite3.Row

    new_db = get_connection()

    users_added = 0
    customers_added = 0
    sales_added = 0

    # Maps old customer IDs to new PostgreSQL customer IDs
    customer_id_map = {}

    try:
        # ---------------------------------
        # 1. MIGRATE USERS
        # ---------------------------------

        old_users = old_db.execute(
            "SELECT * FROM users"
        ).fetchall()

        for user in old_users:
            existing = new_db.execute(
                "SELECT id FROM users WHERE email = %s",
                (user["email"],)
            ).fetchone()

            if existing:
                print("Existing user skipped:", user["email"])
                continue

            new_db.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role, is_active, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    user["name"],
                    user["email"],
                    user["password_hash"],
                    user["role"],
                    bool(user["is_active"]),
                    user["created_at"]
                )
            )

            users_added += 1

        # ---------------------------------
        # 2. MIGRATE CUSTOMERS
        # ---------------------------------

        old_customers = old_db.execute(
            "SELECT * FROM customers"
        ).fetchall()

        for customer in old_customers:

            existing = new_db.execute(
                """
                SELECT id FROM customers
                WHERE customer_name = %s
                AND email IS NOT DISTINCT FROM %s
                AND phone IS NOT DISTINCT FROM %s
                AND address IS NOT DISTINCT FROM %s
                """,
                (
                    customer["customer_name"],
                    customer["email"],
                    customer["phone"],
                    customer["address"]
                )
            ).fetchone()

            if existing:
                new_customer_id = existing["id"]
            else:
                result = new_db.execute(
                    """
                    INSERT INTO customers
                    (customer_name, email, phone, address)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        customer["customer_name"],
                        customer["email"],
                        customer["phone"],
                        customer["address"]
                    )
                )

                new_customer_id = result.fetchone()["id"]
                customers_added += 1

            customer_id_map[customer["id"]] = new_customer_id

        # ---------------------------------
        # 3. MIGRATE SALES
        # ---------------------------------

        old_sales = old_db.execute(
            "SELECT * FROM sales"
        ).fetchall()

        for sale in old_sales:

            existing = new_db.execute(
                """
                SELECT id FROM sales
                WHERE order_id = %s
                AND order_date = %s
                AND product = %s
                AND quantity = %s
                AND sales = %s
                """,
                (
                    sale["order_id"],
                    sale["order_date"],
                    sale["product"],
                    sale["quantity"],
                    sale["sales"]
                )
            ).fetchone()

            if existing:
                print("Existing sale skipped:", sale["order_id"])
                continue

            old_customer_id = sale["customer_id"]

            new_customer_id = None

            if old_customer_id is not None:
                new_customer_id = customer_id_map.get(
                    old_customer_id
                )

            new_db.execute(
                """
                INSERT INTO sales (
                    order_id,
                    order_date,
                    product,
                    category,
                    region,
                    quantity,
                    unit_price,
                    discount,
                    sales,
                    cost,
                    profit,
                    customer_segment,
                    payment_method,
                    customer_id,
                    created_at
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s
                )
                """,
                (
                    sale["order_id"],
                    sale["order_date"],
                    sale["product"],
                    sale["category"],
                    sale["region"],
                    sale["quantity"],
                    sale["unit_price"],
                    sale["discount"],
                    sale["sales"],
                    sale["cost"],
                    sale["profit"],
                    sale["customer_segment"],
                    sale["payment_method"],
                    new_customer_id,
                    sale["created_at"]
                )
            )

            sales_added += 1

        new_db.commit()

        print("\n=== MIGRATION COMPLETED ===")
        print("Users added:", users_added)
        print("Customers added:", customers_added)
        print("Sales added:", sales_added)
        print("\nYour old data is now in Neon PostgreSQL.")

    except Exception as error:
        new_db.rollback()
        print("\nMigration failed:", error)

    finally:
        old_db.close()
        new_db.close()


if __name__ == "__main__":
    migrate_data()
