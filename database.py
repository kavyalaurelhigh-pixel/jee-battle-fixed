"""SQLite for local work, PostgreSQL for a persistent hosted deployment."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATABASE_URL = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
SQLITE_PATH = Path(os.environ.get("SQLITE_PATH", BASE / "instance" / "battle.db"))

class Database:
    def __init__(self, conn, postgres):
        self.conn, self.postgres = conn, postgres

    def execute(self, sql, params=()):
        # All placeholders in our SQL are bound values; no SQL contains a literal '?'.
        return self.conn.execute(sql.replace("?", "%s") if self.postgres else sql, params)

    def executemany(self, sql, params):
        if self.postgres:
            with self.conn.cursor() as cursor:
                cursor.executemany(sql.replace("?", "%s"), params)
        else:
            self.conn.executemany(sql, params)

@contextmanager
def transaction(write=False):
    if DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row
        conn = psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=15,
                               prepare_threshold=None)
        postgres = True
    else:
        if os.environ.get("VERCEL"):
            raise RuntimeError("DATABASE_URL must be configured on Vercel.")
        SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(SQLITE_PATH, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        postgres = False
    db = Database(conn, postgres)
    try:
        if write:
            # Serialize writes so simultaneous requests cannot award Elo twice,
            # accept the same invitation twice, or create duplicate attempts.
            if postgres:
                db.execute("SELECT pg_advisory_xact_lock(71202617)")
            else:
                db.execute("BEGIN IMMEDIATE")
        yield db
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()
