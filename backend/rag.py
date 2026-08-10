"""Retrieval for the RAG assistant.

Kept deliberately small. The runnable path uses TF-IDF cosine similarity
so it works anywhere with no model download and no API key.

Honest note: TF-IDF is not a neural embedding. It is here so the demo
runs offline. The Retriever exposes one method, `search`, so a real
embedding model (Voyage, OpenAI, sentence-transformers) drops in behind
the same interface without touching the rest of the app.
"""

from __future__ import annotations

from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class Retriever:
    def __init__(self, docs_dir: str | Path):
        self.docs_dir = Path(docs_dir)
        self.doc_ids: list[str] = []
        self.doc_texts: list[str] = []
        self._load()
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.doc_texts)

    def _load(self) -> None:
        for path in sorted(self.docs_dir.glob("*.md")):
            self.doc_ids.append(path.stem)
            self.doc_texts.append(path.read_text())
        if not self.doc_texts:
            raise RuntimeError(f"no .md documents found in {self.docs_dir}")

    def search(self, query: str, k: int = 3) -> list[dict]:
        """Return the top k documents for a query with similarity scores."""
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.matrix)[0]
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        results = []
        for i in ranked[:k]:
            results.append(
                {
                    "doc_id": self.doc_ids[i],
                    "score": round(float(scores[i]), 4),
                    "text": self.doc_texts[i],
                }
            )
        return results

    def build_context(self, results: list[dict]) -> str:
        """Format retrieved docs into a context block for the model."""
        blocks = []
        for r in results:
            blocks.append(f"[source: {r['doc_id']}]\n{r['text']}")
        return "\n\n".join(blocks)
