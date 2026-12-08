"""
Reset and build the Book Dashboard database.

Usage:
    python scripts/setup_database.py
"""

import sqlite3
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "data" / "books.db"

SCHEMA_PATH = (
    PROJECT_ROOT
    / "sql"
    / "01_create_book_schema.sql"
)

SEED_PATH = (
    PROJECT_ROOT
    / "sql"
    / "02_insert_books.sql"
)

# --------------------------------------------------
# REMOVE EXISTING DATABASE
# --------------------------------------------------

if DB_PATH.exists():

    DB_PATH.unlink()

    print("✅ Removed existing database")

# --------------------------------------------------
# ENSURE DATA FOLDER EXISTS
# --------------------------------------------------

DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

# --------------------------------------------------
# CREATE DATABASE
# --------------------------------------------------

conn = sqlite3.connect(DB_PATH)

print("✅ Created new database")

# --------------------------------------------------
# APPLY SCHEMA
# --------------------------------------------------

with open(
    SCHEMA_PATH,
    "r",
    encoding="utf-8"
) as file:

    conn.executescript(
        file.read()
    )

print("✅ Applied schema")

# --------------------------------------------------
# LOAD SEED DATA (OPTIONAL)
# --------------------------------------------------

if SEED_PATH.exists():

    with open(
        SEED_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        conn.executescript(
            file.read()
        )

    print("✅ Loaded seed data")

else:

    print("ℹ️ No seed file found")

# --------------------------------------------------
# VERIFY TABLES
# --------------------------------------------------

cursor = conn.cursor()

tables = cursor.execute(
    """
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    ORDER BY name
    """
).fetchall()

print("\nTables:")

for table in tables:

    print(
        f"   • {table[0]}"
    )

# --------------------------------------------------
# FINISH
# --------------------------------------------------

conn.commit()
conn.close()

print("\n✅ Database setup complete")
print(f"📚 {DB_PATH}")