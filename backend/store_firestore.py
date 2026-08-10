"""Optional NoSQL store (Firestore).

This is the NoSQL counterpart to store.py (which uses SQLite / Cloud SQL).
It is NOT imported by the running app. It exists to show the same logging
against a NoSQL database, which the job asks for.

To use it: pip install google-cloud-firestore, then import log_turn from
here instead of from store.py. Requires GCP credentials.
"""

from __future__ import annotations


def log_turn(query: str, sources: list[str], answer: str) -> None:
    from google.cloud import firestore  # imported lazily; optional dep

    db = firestore.Client()
    db.collection("chat_log").add(
        {
            "query": query,
            "sources": sources,
            "answer": answer,
            "ts": firestore.SERVER_TIMESTAMP,
        }
    )


def recent(limit: int = 20) -> list[dict]:
    from google.cloud import firestore

    db = firestore.Client()
    docs = (
        db.collection("chat_log")
        .order_by("ts", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )
    return [d.to_dict() for d in docs]
