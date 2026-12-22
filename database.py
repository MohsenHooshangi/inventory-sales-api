import os
import sqlite3


def get_connection() -> sqlite3.Connection:
    database_path = os.getenv("DATABASE_PATH", "shop.sqlite3")

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db() -> None:
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id BLOB PRIMARY KEY NOT NULL,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                quantity INTEGER NOT NULL CHECK (quantity >= 0)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS item_id_sequence (
                id INTEGER PRIMARY KEY AUTOINCREMENT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone_number TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                total_amount REAL NOT NULL
                    CHECK (total_amount >= 0),
                canceled INTEGER NOT NULL DEFAULT 0
                    CHECK (canceled IN (0, 1)),
                FOREIGN KEY (customer_id)
                    REFERENCES customers(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS transaction_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id INTEGER NOT NULL,
                item_id BLOB NOT NULL,
                quantity INTEGER NOT NULL
                    CHECK (quantity > 0),
                sale_price REAL NOT NULL
                    CHECK (sale_price >= 0),
                FOREIGN KEY (transaction_id)
                    REFERENCES transactions(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS deleted_sale_items (
                transaction_item_id INTEGER PRIMARY KEY,
                FOREIGN KEY (transaction_item_id)
                    REFERENCES transaction_items(id)
            )
        """)

        connection.execute("""
            CREATE TRIGGER IF NOT EXISTS track_deleted_items
            BEFORE DELETE ON items
            FOR EACH ROW
            BEGIN
                INSERT OR IGNORE INTO deleted_sale_items (
                    transaction_item_id
                )
                SELECT id
                FROM transaction_items
                WHERE item_id = OLD.id;
            END
        """)

        connection.commit()

    finally:
        connection.close()
