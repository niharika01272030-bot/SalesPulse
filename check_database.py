
import sqlite3

connection = sqlite3.connect("database/sales_management.db")
cursor = connection.cursor()

tables = cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""").fetchall()

print("\n=== SALES PULSE DATABASE TABLES ===")

for table in tables:
    table_name = table[0]
    print(f"\nTable: {table_name}")

    columns = cursor.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    for column in columns:
        print(" -", column[1], "|", column[2])

    count = cursor.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print("Total records:", count)

connection.close()
