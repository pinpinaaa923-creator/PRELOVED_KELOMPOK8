<<<<<<< HEAD
import hashlib
import os
import sqlite3
import pandas as pd


class DatabaseManager:

    def __init__(self, db_path: str = "data/preloved_data.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_tables()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _init_tables(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id TEXT PRIMARY KEY,
                    seller_id TEXT,
                    title TEXT NOT NULL,
                    price INTEGER,
                    condition TEXT,
                    size TEXT,
                    categories TEXT,
                    like_count INTEGER,
                    created_at TEXT,
                    product_url TEXT,
                    thumbnail_url TEXT,
                    description TEXT,
                    search_keyword TEXT,
                    scraped_at TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT DEFAULT 'member'
                )
            """)

            default_users = [
                (
                    "admin",
                    self._hash_password("kelompok8"),
                    "Admin Kelompok 8",
                    "admin",
                ),
                (
                    "dosen",
                    self._hash_password("dosen123"),
                    "Putra Pribowo (Dosen)",
                    "reviewer",
                ),
            ]
            cursor.executemany(
                """
                INSERT OR IGNORE INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
            """,
                default_users,
            )
            conn.commit()

    def verify_login(self, username: str, password: str) -> dict | None:
        pwd_hash = self._hash_password(password)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT username, full_name, role FROM users WHERE username = ? AND password_hash = ?",
                (username.strip(), pwd_hash),
            )
            row = cursor.fetchone()
            if row:
                return {"username": row[0], "full_name": row[1], "role": row[2]}
        return None

    def save_products(self, df: pd.DataFrame) -> int:
        if df.empty:
            return 0

        df = df.dropna(subset=["product_id"]).copy()
        columns = list(df.columns)
        placeholders = ", ".join(["?"] * len(columns))
        col_names = ", ".join(columns)
        query = f"INSERT OR REPLACE INTO products ({col_names}) VALUES ({placeholders})"

        rows = []
        for _, row in df.iterrows():
            clean_row = []
            for col in columns:
                val = row[col]
                if pd.isna(val):
                    clean_row.append("")
                elif col in ["price", "like_count"]:
                    clean_row.append(int(float(val)))
                else:
                    clean_row.append(str(val))
            rows.append(tuple(clean_row))

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, rows)
            conn.commit()
            return len(rows)

    def load_all_products(self) -> pd.DataFrame:
        with self._get_connection() as conn:
            return pd.read_sql_query(
                "SELECT * FROM products ORDER BY scraped_at DESC, product_id DESC",
                conn,
            )

    def clear_products(self):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM products")
            conn.commit()
=======
import hashlib
import os
import sqlite3
import pandas as pd


class DatabaseManager:

    def __init__(self, db_path: str = "data/preloved_data.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_tables()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _init_tables(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id TEXT PRIMARY KEY,
                    seller_id TEXT,
                    title TEXT NOT NULL,
                    price INTEGER,
                    condition TEXT,
                    size TEXT,
                    categories TEXT,
                    like_count INTEGER,
                    created_at TEXT,
                    product_url TEXT,
                    thumbnail_url TEXT,
                    description TEXT,
                    search_keyword TEXT,
                    scraped_at TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT DEFAULT 'member'
                )
            """)

            default_users = [
                (
                    "admin",
                    self._hash_password("kelompok8"),
                    "Admin Kelompok 8",
                    "admin",
                ),
                (
                    "dosen",
                    self._hash_password("dosen123"),
                    "Putra Pribowo (Dosen)",
                    "reviewer",
                ),
            ]
            cursor.executemany(
                """
                INSERT OR IGNORE INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
            """,
                default_users,
            )
            conn.commit()

    def verify_login(self, username: str, password: str) -> dict | None:
        pwd_hash = self._hash_password(password)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT username, full_name, role FROM users WHERE username = ? AND password_hash = ?",
                (username.strip(), pwd_hash),
            )
            row = cursor.fetchone()
            if row:
                return {"username": row[0], "full_name": row[1], "role": row[2]}
        return None

    def save_products(self, df: pd.DataFrame) -> int:
        if df.empty:
            return 0

        df = df.dropna(subset=["product_id"]).copy()
        columns = list(df.columns)
        placeholders = ", ".join(["?"] * len(columns))
        col_names = ", ".join(columns)
        query = f"INSERT OR REPLACE INTO products ({col_names}) VALUES ({placeholders})"

        rows = []
        for _, row in df.iterrows():
            clean_row = []
            for col in columns:
                val = row[col]
                if pd.isna(val):
                    clean_row.append("")
                elif col in ["price", "like_count"]:
                    clean_row.append(int(float(val)))
                else:
                    clean_row.append(str(val))
            rows.append(tuple(clean_row))

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, rows)
            conn.commit()
            return len(rows)

    def load_all_products(self) -> pd.DataFrame:
        with self._get_connection() as conn:
            return pd.read_sql_query(
                "SELECT * FROM products ORDER BY scraped_at DESC, product_id DESC",
                conn,
            )

    def clear_products(self):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM products")
            conn.commit()
>>>>>>> 8caa903d35f8865c2b14e041dbd50afe80148c1c
