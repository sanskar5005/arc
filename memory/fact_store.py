import sqlite3
from datetime import datetime

DB_PATH = r"C:\ARC\memory\arc_memory.db"


def _conn():
    return sqlite3.connect(DB_PATH)


def init():
    with _conn() as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS facts ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "category TEXT NOT NULL DEFAULT 'general', "
            "fact TEXT NOT NULL UNIQUE, "
            "created_at TEXT NOT NULL, "
            "updated_at TEXT NOT NULL)"
        )


def add_fact(fact, category="general"):
    fact = fact.strip()
    if not fact:
        return None
    init()
    now = datetime.now().isoformat(timespec="seconds")
    with _conn() as c:
        try:
            cur = c.execute(
                "INSERT INTO facts (category, fact, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (category, fact, now, now),
            )
            return cur.lastrowid
        except sqlite3.IntegrityError:
            c.execute("UPDATE facts SET updated_at = ? WHERE fact = ?", (now, fact))
            return None


def list_facts():
    init()
    with _conn() as c:
        return c.execute("SELECT id, category, fact FROM facts ORDER BY id").fetchall()


def search_facts(word):
    init()
    with _conn() as c:
        return c.execute(
            "SELECT id, category, fact FROM facts WHERE fact LIKE ? ORDER BY id",
            ("%" + word + "%",),
        ).fetchall()


def delete_fact(fact_id):
    init()
    with _conn() as c:
        cur = c.execute("DELETE FROM facts WHERE id = ?", (fact_id,))
        return cur.rowcount > 0
