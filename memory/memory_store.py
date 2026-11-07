"""Memory store: A.R.C. ki yaaddasht (SQLite database)."""

import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arc_memory.db")


class MemoryStore:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._create_table()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _create_table(self) -> None:
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS notes ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "content TEXT NOT NULL, "
                "created_at TEXT NOT NULL)"
            )

    def add_note(self, content: str) -> int:
        """Nayi baat save karta hai aur uski id deta hai."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO notes (content, created_at) VALUES (?, ?)",
                (content.strip(), now),
            )
            return cursor.lastrowid

    def list_notes(self, limit: int = 10) -> list:
        """Sabse nayi baatein pehle."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, content, created_at FROM notes ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return rows

    def search_notes(self, keyword: str) -> list:
        """Keyword wali saari baatein dhoondhta hai."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, content, created_at FROM notes "
                "WHERE content LIKE ? ORDER BY id DESC",
                (f"%{keyword.strip()}%",),
            ).fetchall()
        return rows

    def delete_note(self, note_id: int) -> bool:
        """Id se ek baat hatata hai. True = hata di, False = id nahi mili."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return cursor.rowcount > 0
