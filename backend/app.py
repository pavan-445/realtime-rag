"""FastAPI backend: the real-time RAG service.

Endpoints:
- GET  /health         liveness check (used by Cloud Run)
- GET  /chat?q=...     Server-Sent Events stream of the answer, live
- GET  /eval           run the retrieval eval and return the report
- GET  /history        recent logged turns

The /chat endpoint is the real-time part. It retrieves, then streams the
answer token by token as the model produces it, so the user sees words
appear immediately instead of waiting for the full response.
"""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .eval import evaluate
from .llm import get_llm
from .rag import Retriever
from .store import init_db, log_turn, recent

DOCS_DIR = Path(__file__).parent / "data" / "docs"

app = FastAPI(title="Realtime RAG Assistant")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your frontend origin in production
    allow_methods=["*"],
    allow_headers=["*"],
)

retriever = Retriever(DOCS_DIR)
init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "docs_indexed": len(retriever.doc_ids)}


@app.get("/chat")
async def chat(q: str):
    """Stream a grounded answer as Server-Sent Events."""
    results = retriever.search(q, k=3)
    context = retriever.build_context(results)
    source_ids = [r["doc_id"] for r in results]
    llm = get_llm()

    async def event_stream():
        # First event: tell the client which sources were retrieved.
        yield f"event: sources\ndata: {json.dumps(source_ids)}\n\n"

        collected = []
        async for chunk in llm.stream(q, context):
            collected.append(chunk)
            # Each token is its own SSE data event.
            yield f"data: {json.dumps(chunk)}\n\n"

        answer = "".join(collected)
        log_turn(q, source_ids, answer)
        yield "event: done\ndata: end\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/eval")
def run_eval() -> dict:
    return evaluate(retriever)


@app.get("/history")
def history() -> list[dict]:
    return recent()
