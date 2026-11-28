"""Tiny DB layer: MySQL (default) or SQLite (zero-setup fallback). No ORM needed."""
import sqlite3
import pandas as pd
from . import config

KB_COLS = ["id", "category", "topic", "content_text", "keywords", "last_updated", "status"]

_SQLITE_DDL = [
    """CREATE TABLE IF NOT EXISTS knowledge_base (
        id INTEGER PRIMARY KEY, category TEXT NOT NULL, topic TEXT NOT NULL,
        content_text TEXT NOT NULL, keywords TEXT, last_updated TEXT, status TEXT DEFAULT 'Active')""",
    """CREATE TABLE IF NOT EXISTS chat_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL, question TEXT NOT NULL,
        answer TEXT NOT NULL, kb_id INTEGER, confidence REAL, answered INTEGER DEFAULT 1,
        provider TEXT, latency_ms INTEGER, feedback INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT, chat_log_id INTEGER, question TEXT NOT NULL,
        email TEXT, status TEXT DEFAULT 'Open', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
]


class DB:
    def __init__(self, backend=None, sqlite_path=None):
        self.backend = (backend or config.DB_BACKEND).lower()
        self.sqlite_path = sqlite_path or config.SQLITE_PATH
        self.ph = "?" if self.backend == "sqlite" else "%s"
        self._ensure_schema()

    # ---------- connections ----------
    def _connect(self, with_db=True):
        if self.backend == "sqlite":
            conn = sqlite3.connect(self.sqlite_path)
            conn.row_factory = sqlite3.Row
            return conn
        import pymysql
        cfg = dict(config.MYSQL)
        if not with_db:
            cfg.pop("database")
        return pymysql.connect(charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor,
                               autocommit=True, **cfg)

    def _ensure_schema(self):
        if self.backend == "sqlite":
            conn = self._connect()
            for ddl in _SQLITE_DDL:
                conn.execute(ddl)
            conn.commit(); conn.close()
            return
        sql = open(_schema_path(), encoding="utf-8").read()
        conn = self._connect(with_db=False)
        try:
            with conn.cursor() as cur:
                for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
                    cur.execute(stmt)
        finally:
            conn.close()

    # ---------- helpers ----------
    def query(self, sql, params=()):
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            rows = cur.fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def execute(self, sql, params=()):
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()

    # ---------- knowledge base ----------
    def load_kb(self, only_active=True) -> pd.DataFrame:
        rows = self.query("SELECT * FROM knowledge_base ORDER BY id")
        df = pd.DataFrame(rows, columns=KB_COLS) if rows else pd.DataFrame(columns=KB_COLS)
        if only_active and not df.empty:
            df = df[df["status"].astype(str).str.lower() == "active"]
        return df.reset_index(drop=True)

    def replace_kb(self, df: pd.DataFrame) -> int:
        df = normalize_kb(df)
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM knowledge_base")
            ins = (f"INSERT INTO knowledge_base ({','.join(KB_COLS)}) "
                   f"VALUES ({','.join([self.ph] * len(KB_COLS))})")
            for r in df[KB_COLS].itertuples(index=False):
                cur.execute(ins, tuple(None if pd.isna(v) else v for v in r))
            conn.commit()
        finally:
            conn.close()
        return len(df)

    # ---------- logs / tickets ----------
    def log_chat(self, session_id, question, answer, kb_id, confidence, answered, provider, latency_ms):
        return self.execute(
            f"INSERT INTO chat_logs (session_id,question,answer,kb_id,confidence,answered,provider,latency_ms) "
            f"VALUES ({','.join([self.ph] * 8)})",
            (session_id, question, answer, kb_id, float(confidence), int(answered), provider, int(latency_ms)))

    def set_feedback(self, chat_log_id, value):
        self.execute(f"UPDATE chat_logs SET feedback={self.ph} WHERE id={self.ph}", (value, chat_log_id))

    def create_ticket(self, chat_log_id, question, email):
        return self.execute(
            f"INSERT INTO tickets (chat_log_id,question,email) VALUES ({self.ph},{self.ph},{self.ph})",
            (chat_log_id, question, email))

    def set_ticket_status(self, ticket_id, status):
        self.execute(f"UPDATE tickets SET status={self.ph} WHERE id={self.ph}", (status, ticket_id))

    def tickets(self):
        return pd.DataFrame(self.query("SELECT * FROM tickets ORDER BY id DESC"))

    def logs(self):
        return pd.DataFrame(self.query("SELECT * FROM chat_logs ORDER BY id DESC"))


def normalize_kb(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    missing = {"topic", "content_text"} - set(df.columns)
    if missing:
        raise ValueError(f"Excel sheet is missing required columns: {sorted(missing)}")
    if "id" not in df.columns:
        df["id"] = range(1, len(df) + 1)
    for c in KB_COLS:
        if c not in df.columns:
            df[c] = "Active" if c == "status" else ("General" if c == "category" else None)
    df["status"] = df["status"].fillna("Active")
    df["last_updated"] = pd.to_datetime(df["last_updated"], errors="coerce").dt.strftime("%Y-%m-%d")
    df["id"] = df["id"].astype(int)
    return df[KB_COLS]


def _schema_path():
    import os
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "sql", "schema.sql")
