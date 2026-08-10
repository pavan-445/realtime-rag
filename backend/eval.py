"""Retrieval evaluation.

The job asks for evaluation pipelines. This is the smallest honest one:
a set of questions each mapped to the document that should be retrieved,
scored with hit@k and mean reciprocal rank (MRR).

Why this matters: a RAG system that retrieves the wrong document will
answer confidently and wrongly. Eval is how you catch that before a user
does. Real systems grow this into faithfulness and answer-quality checks.
"""

from __future__ import annotations

from .rag import Retriever

# (question, doc_id that should be retrieved). Grows as docs grow.
GOLDEN_SET = [
    ("How do I deploy the service to the cloud?", "deployment"),
    ("What database does the app use for logging?", "architecture"),
    ("How does retrieval find the right document?", "rag_overview"),
]


def evaluate(retriever: Retriever, k: int = 3) -> dict:
    hits = 0
    reciprocal_ranks = []
    per_q = []
    for question, expected in GOLDEN_SET:
        results = retriever.search(question, k=k)
        ids = [r["doc_id"] for r in results]
        if expected in ids:
            rank = ids.index(expected) + 1
            hits += 1
            reciprocal_ranks.append(1.0 / rank)
        else:
            rank = None
            reciprocal_ranks.append(0.0)
        per_q.append({"question": question, "expected": expected, "retrieved": ids, "rank": rank})

    n = len(GOLDEN_SET)
    return {
        "n_questions": n,
        "hit_rate_at_k": round(hits / n, 4),
        "mrr": round(sum(reciprocal_ranks) / n, 4),
        "k": k,
        "per_question": per_q,
    }
