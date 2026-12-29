"""Portable SQL store. PostgreSQL in Compose; SQLite for standalone runs/tests."""
import os, sqlite3
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def connect():
    url = os.environ.get("DATABASE_URL", "")
    if url.startswith("postgres"):
        import psycopg
        from psycopg.rows import dict_row
        conn = psycopg.connect(url, row_factory=dict_row)
    else:
        path = Path(os.environ.get("SQLITE_PATH", "data/finintel.db"))
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def query(c, sql, values=()):
    if not isinstance(c, sqlite3.Connection):
        sql = sql.replace("?", "%s")
    return c.execute(sql, values)

def rows(sql, values=()):
    with connect() as c:
        return [dict(r) for r in query(c, sql, values).fetchall()]

def write(sql, values=()):
    with connect() as c:
        query(c, sql, values)

def init():
    with connect() as c:
        for sql in [
            """CREATE TABLE IF NOT EXISTS documents (id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, created TEXT NOT NULL, amount DOUBLE PRECISION, vendor TEXT, invoice_no TEXT, body TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS chunks (id TEXT PRIMARY KEY, document_id TEXT NOT NULL REFERENCES documents(id), page INTEGER NOT NULL, body TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS transactions (id TEXT PRIMARY KEY, vendor TEXT NOT NULL, amount DOUBLE PRECISION NOT NULL, currency TEXT NOT NULL, date TEXT NOT NULL, reference TEXT NOT NULL, category TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS audits (id TEXT PRIMARY KEY, event TEXT NOT NULL, detail TEXT NOT NULL, created TEXT NOT NULL)""",
            "CREATE INDEX IF NOT EXISTS tx_date_idx ON transactions(date,id)",
            "CREATE INDEX IF NOT EXISTS tx_ref_idx ON transactions(reference)",
            "CREATE INDEX IF NOT EXISTS chunk_doc_idx ON chunks(document_id)",
        ]: query(c, sql)
