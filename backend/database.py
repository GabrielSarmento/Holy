"""Holy Lyrics - SQLite database (lib única, zero dependências)."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "holy_lyrics.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT    NOT NULL,
                title      TEXT    NOT NULL,
                lyrics     TEXT    DEFAULT '',
                created_at TEXT    NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS current_state (
                id            INTEGER PRIMARY KEY,
                submission_id INTEGER,
                updated_at    TEXT
            )
            """
        )
        conn.commit()


def add_submission(name: str, title: str, lyrics: str = "") -> int:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO submissions (name, title, lyrics, created_at) VALUES (?, ?, ?, ?)",
            (name.strip(), title.strip(), (lyrics or "").strip(), now),
        )
        conn.commit()
        return cur.lastrowid


def list_submissions() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, title, lyrics, created_at FROM submissions ORDER BY created_at DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def get_submission(submission_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, name, title, lyrics, created_at FROM submissions WHERE id = ?",
            (submission_id,),
        ).fetchone()
        return dict(row) if row else None


def set_current(submission_id: int) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        conn.execute("DELETE FROM current_state WHERE id = 1")
        conn.execute(
            "INSERT INTO current_state (id, submission_id, updated_at) VALUES (1, ?, ?)",
            (submission_id, now),
        )
        conn.commit()


def clear_current() -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM current_state WHERE id = 1")
        conn.commit()


def get_current() -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT s.id, s.name, s.title, s.lyrics, s.created_at, c.updated_at
            FROM current_state c
            JOIN submissions s ON s.id = c.submission_id
            WHERE c.id = 1
            """
        ).fetchone()
        return dict(row) if row else None


def delete_submission(submission_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM submissions WHERE id = ?", (submission_id,))
        conn.execute(
            "DELETE FROM current_state WHERE submission_id = ?", (submission_id,)
        )
        conn.commit()
