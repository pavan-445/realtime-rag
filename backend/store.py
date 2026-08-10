"""Minimal SQLite logging.

Relational database touchpoint. Every question, the sources it retrieved,
and the answer are logged. This is real and runs locally. In production
on GCP you would swap this for Cloud SQL (relational) or Firestore
(NoSQL). See store_firestore.py for the NoSQL variant.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "chat_log.db"


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT DEFAULT CURRENT_TIMESTAMP,
            query TEXT NOT NULL,
            sources TEXT NOT NULL,
            answer TEXT NOT NULL
        )
        """
    )
    con.commit()
    con.close()


def log_turn(query: str, sources: list[str], answer: str) -> None:
    con = sqlite3.connect(DB_PATH)
    con.execute(
        "INSERT INTO chat_log (query, sources, answer) VALUES (?, ?, ?)",
        (query, ",".join(sources), answer),
    )
    con.commit()
    con.close()


def recent(limit: int = 20) -> list[dict]:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT ts, query, sources, answer FROM chat_log ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    con.close()
    return [dict(r) for r in rows]
