
from getpass import getpass

from db import get_connection
from auth import hash_password


def create_admin():
    print("=== Create Admin Account ===")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Create admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email or not password:
        print("All fields are required.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    connection = get_connection()

    try:
        existing_user = connection.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_user:
            print("An account with this email already exists.")
            return

        password_hash = hash_password(password)

        connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, 'admin')
            """,
            (name, email, password_hash)
        )

        connection.commit()
        print("Admin account created successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    create_admin()
