import os
import sqlite3
from contextlib import contextmanager
from config import Config

# Try importing pymysql if MySQL engine is used
try:
    import pymysql
    import pymysql.cursors
    HAS_PYMYSQL = True
except ImportError:
    HAS_PYMYSQL = False

class MySQLCompatibleCursor:
    def __init__(self, cursor):
        self._cursor = cursor
    def execute(self, query, params=None):
        clean_q = query.replace("datetime('now')", "NOW()").replace("DATETIME('now')", "NOW()").replace("?", "%s")
        return self._cursor.execute(clean_q, params or ())
    def executemany(self, query, params):
        clean_q = query.replace("datetime('now')", "NOW()").replace("DATETIME('now')", "NOW()").replace("?", "%s")
        return self._cursor.executemany(clean_q, params)
    def __getattr__(self, name):
        return getattr(self._cursor, name)

class MySQLCompatibleConnection:
    def __init__(self, conn):
        self._conn = conn
    def cursor(self, *args, **kwargs):
        return MySQLCompatibleCursor(self._conn.cursor(*args, **kwargs))
    def __getattr__(self, name):
        return getattr(self._conn, name)

class Database:
    @staticmethod
    def get_connection():
        """Returns a raw connection based on the configured engine."""
        if Config.DB_ENGINE == 'mysql' and HAS_PYMYSQL:
            raw_conn = pymysql.connect(
                host=Config.MYSQL_HOST,
                port=Config.MYSQL_PORT,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DB,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False
            )
            return MySQLCompatibleConnection(raw_conn)
        else:
            # Default to SQLite
            conn = sqlite3.connect(Config.SQLITE_DB_PATH)
            conn.row_factory = sqlite3.Row
            # Enable foreign key enforcement and triggers in SQLite
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn

    @staticmethod
    @contextmanager
    def connection_scope():
        """Context manager for normal read/write operations with auto-cleanup."""
        conn = Database.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def _normalize_query(query):
        """Converts ? placeholders to %s if running against MySQL."""
        if Config.DB_ENGINE == 'mysql':
            return query.replace('?', '%s')
        return query

    @staticmethod
    def query_all(query, params=None):
        """Execute a SELECT query and return a list of dictionaries."""
        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(Database._normalize_query(query), params or ())
            rows = cursor.fetchall()
            if Config.DB_ENGINE == 'mysql' and HAS_PYMYSQL:
                return rows
            # Convert SQLite rows to standard python dicts
            return [dict(row) for row in rows]

    @staticmethod
    def query_one(query, params=None):
        """Execute a SELECT query and return a single row as a dictionary, or None."""
        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(Database._normalize_query(query), params or ())
            row = cursor.fetchone()
            if row is None:
                return None
            if Config.DB_ENGINE == 'mysql' and HAS_PYMYSQL:
                return row
            return dict(row)

    @staticmethod
    def execute(query, params=None):
        """Execute an INSERT/UPDATE/DELETE query and return affected rows / lastrowid."""
        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(Database._normalize_query(query), params or ())
            return cursor.lastrowid

    @staticmethod
    def init_database(force_reseed=False):
        """Initializes database schema and seed data if not already present."""
        if Config.DB_ENGINE == 'sqlite':
            db_exists = os.path.exists(Config.SQLITE_DB_PATH)
            if not db_exists or force_reseed:
                print(f"[Database] Initializing SQLite database at: {Config.SQLITE_DB_PATH}")
                conn = sqlite3.connect(Config.SQLITE_DB_PATH)
                conn.execute("PRAGMA foreign_keys = ON;")
                schema_path = os.path.join(Config.BASE_DIR, 'sql', 'schema_sqlite.sql')
                seed_path = os.path.join(Config.BASE_DIR, 'sql', 'seed_data.sql')
                
                with open(schema_path, 'r', encoding='utf-8') as f:
                    conn.executescript(f.read())
                with open(seed_path, 'r', encoding='utf-8') as f:
                    conn.executescript(f.read())
                conn.commit()
                conn.close()
                print("[Database] SQLite database schema & seeds created successfully.")
            else:
                # Quick verification that tables exist
                conn = sqlite3.connect(Config.SQLITE_DB_PATH)
                cursor = conn.cursor()
                cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='vehicles'")
                if cursor.fetchone()[0] == 0:
                    conn.close()
                    Database.init_database(force_reseed=True)
                else:
                    conn.close()
