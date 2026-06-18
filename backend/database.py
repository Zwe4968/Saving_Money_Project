import sqlite3
import mysql.connector
from mysql.connector import errorcode
import config

def get_db_connection():
    """Returns a database connection based on config.DATABASE_TYPE."""
    if config.DATABASE_TYPE == "mysql":
        try:
            return mysql.connector.connect(
                host=config.DB_HOST,
                port=config.DB_PORT,
                user=config.DB_USER,
                password=config.DB_PASSWORD,
                database=config.DB_NAME
            )
        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_BAD_DB_ERROR:
                # Try to connect without DB to create it
                conn = mysql.connector.connect(
                    host=config.DB_HOST,
                    port=config.DB_PORT,
                    user=config.DB_USER,
                    password=config.DB_PASSWORD
                )
                cursor = conn.cursor()
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
                conn.commit()
                cursor.close()
                conn.close()
                # Reconnect
                return mysql.connector.connect(
                    host=config.DB_HOST,
                    port=config.DB_PORT,
                    user=config.DB_USER,
                    password=config.DB_PASSWORD,
                    database=config.DB_NAME
                )
            else:
                raise err
    else:
        # SQLite connection
        conn = sqlite3.connect(config.DATABASE_SQLITE_FILE)
        # Enable foreign keys support in SQLite
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        return conn

def db_query(query, params=(), fetchall=False, fetchone=False, commit=False):
    """
    Executes a query and handles connection lifecycle.
    Returns dictionaries for row objects.
    """
    conn = get_db_connection()
    result = None
    try:
        if config.DATABASE_TYPE == "mysql":
            # Use dictionary cursor for MySQL
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            if commit:
                conn.commit()
                result = cursor.lastrowid
            elif fetchall:
                result = cursor.fetchall()
            elif fetchone:
                result = cursor.fetchone()
            cursor.close()
        else:
            # SQLite
            # Convert MySQL query placeholders (%s) to SQLite (?)
            sqlite_query = query.replace("%s", "?")
            cursor = conn.cursor()
            cursor.execute(sqlite_query, params)
            if commit:
                conn.commit()
                result = cursor.lastrowid
            elif fetchall:
                rows = cursor.fetchall()
                result = [dict(row) for row in rows]
            elif fetchone:
                row = cursor.fetchone()
                result = dict(row) if row else None
            cursor.close()
    except Exception as e:
        if commit:
            conn.rollback()
        raise e
    finally:
        conn.close()
    return result

def init_db():
    """Initializes tables for MySQL or SQLite and seeds initial data."""
    if config.DATABASE_TYPE == "mysql":
        # Run the schema.sql file
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            with open("schema.sql", "r", encoding="utf-8") as f:
                schema_sql = f.read()
            # Split by semicolon to run statements sequentially
            # Filter out empty statements
            statements = [s.strip() for s in schema_sql.split(";") if s.strip()]
            for statement in statements:
                # We skip USE finvue_db or database creation if already handled
                if statement.upper().startswith("CREATE DATABASE") or statement.upper().startswith("USE"):
                    continue
                cursor.execute(statement)
            conn.commit()
        except Exception as e:
            print(f"Error initializing MySQL: {e}")
        finally:
            cursor.close()
            conn.close()
    else:
        # Programmatic SQLite creation (SQLite-specific syntax)
        db_query("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                avatar_url TEXT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """, commit=True)

        db_query("""
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                balance REAL NOT NULL DEFAULT 0.00,
                principal_balance REAL NULL,
                type TEXT NOT NULL DEFAULT 'Bank',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """, commit=True)
        
        db_query("""
            CREATE TABLE IF NOT EXISTS liabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                amount REAL NOT NULL DEFAULT 0.00,
                due_date TEXT NOT NULL,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """, commit=True)
        
        db_query("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                icon TEXT NOT NULL,
                color TEXT NOT NULL,
                UNIQUE(name, type)
            );
        """, commit=True)
        
        db_query("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                type TEXT NOT NULL,
                category_id INTEGER NULL,
                amount REAL NOT NULL,
                account_id INTEGER NULL,
                to_account_id INTEGER NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
                FOREIGN KEY (account_id) REFERENCES accounts(id) ON DELETE SET NULL,
                FOREIGN KEY (to_account_id) REFERENCES accounts(id) ON DELETE SET NULL
            );
        """, commit=True)

    # Migration: add avatar_url to users table if it doesn't exist yet (for databases created before this column existed)
    try:
        column_type = "VARCHAR(255) NULL" if config.DATABASE_TYPE == "mysql" else "TEXT NULL"
        db_query(f"ALTER TABLE users ADD COLUMN avatar_url {column_type}", commit=True)
    except Exception:
        pass

    # Migration: add principal_balance to accounts table if it doesn't exist yet
    try:
        column_type = "DECIMAL(15, 2) NULL" if config.DATABASE_TYPE == "mysql" else "REAL NULL"
        db_query(f"ALTER TABLE accounts ADD COLUMN principal_balance {column_type}", commit=True)
    except Exception:
        pass

    # Backfill principal_balance for accounts created before this column existed
    db_query("UPDATE accounts SET principal_balance = balance WHERE principal_balance IS NULL", commit=True)

    # Database-agnostic category seeding (check count and insert if empty)
    categories_count = db_query("SELECT COUNT(*) as count FROM categories", fetchone=True)
    if categories_count and categories_count["count"] == 0:
        default_categories = [
            # Expense Categories
            ("Food", "expense", "fa-utensils", "#ff5b5b"),
            ("Transport", "expense", "fa-car", "#3498db"),
            ("Shopping", "expense", "fa-shopping-bag", "#9b59b6"),
            ("Bills", "expense", "fa-file-invoice-dollar", "#f1c40f"),
            ("Entertainment", "expense", "fa-gamepad", "#e67e22"),
            ("Education", "expense", "fa-graduation-cap", "#1abc9c"),
            ("Healthcare", "expense", "fa-notes-medical", "#e74c3c"),
            ("Other", "expense", "fa-ellipsis-h", "#95a5a6"),
            # Income Categories
            ("Salary", "income", "fa-wallet", "#2ecc71"),
            ("Freelance", "income", "fa-laptop-code", "#3498db"),
            ("Bonus", "income", "fa-gift", "#e74c3c"),
            ("Other", "income", "fa-plus-circle", "#95a5a6")
        ]
        for cat in default_categories:
            db_query(
                "INSERT INTO categories (name, type, icon, color) VALUES (%s, %s, %s, %s)",
                cat,
                commit=True
            )
        print("Default categories seeded successfully.")
