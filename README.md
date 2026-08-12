# Realtime RAG Assistant

I built this project to show what a real, working RAG (retrieval-augmented generation) system looks like end to end — not just a notebook demo, but an actual API, a streaming frontend, an evaluation step, and a deployment path to Google Cloud.

Ask a question and watch the answer stream back token by token, grounded in the documents it retrieved, with the sources listed alongside it.

## Why this exists

Most RAG demos I'd come across stopped at a script that answers questions in a terminal. I wanted to push past that and build something closer to a real product: an API that streams responses live, a retrieval step that's actually measured instead of assumed to work, a proper frontend, and a deployment setup on Google Cloud that isn't just theoretical. This is that attempt.

## Running it locally (no API keys needed)

By default the backend runs fully offline. A mock model streams back a grounded answer so you can see the real-time behavior working end to end without needing any credentials. Add an API key later if you want real model output — the architecture doesn't change either way.

```bash
# backend — run this from the project root, not from inside backend/
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload   # http://127.0.0.1:8000
```

```bash
# frontend — in a new terminal
cd frontend
npm install
npm run dev   # http://127.0.0.1:5173
```

To get real model output instead of the mock:

```bash
export ANTHROPIC_API_KEY=sk-...   # then restart the backend
```

## Seeing the streaming actually work

The `/chat` endpoint sends each token as its own Server-Sent Event, so the browser paints words as they're generated instead of waiting for the full response. Note the increasing timestamps below:

```
0.126s  event: sources
0.126s  data: ["deployment", "architecture", "rag_overview"]
0.126s  data: "Based "
0.146s  data: "on "
0.167s  data: "the "
0.187s  data: "retrieved "
```

## Evaluating retrieval

A RAG system can fail quietly if it retrieves the wrong document — the answer might still sound fine. `/eval` checks retrieval against a small golden set and reports hit rate and mean reciprocal rank:

```bash
curl -s http://127.0.0.1:8000/eval
# {"hit_rate_at_k": 1.0, "mrr": 1.0, ...}
```

## Where each piece lives

| What | Where |
|---|---|
| Python backend | `backend/` — FastAPI service, typed, kept in small modules |
| REST API / microservice | `backend/app.py` |
| RAG + evaluation | `backend/rag.py`, `backend/eval.py` |
| LLM integration + streaming | `backend/llm.py`, SSE handling in `backend/app.py` |
| React / TypeScript frontend | `frontend/` — Vite app with a streaming chat UI |
| Relational storage | `backend/store.py` (SQLite locally, Cloud SQL in production) |
| NoSQL option | `backend/store_firestore.py` (optional Firestore) |
| Cloud deployment | `Dockerfile`, `cloudbuild.yaml`, `infra/main.tf` (Cloud Run) |
| Infrastructure as code | `infra/main.tf` — Terraform for Cloud Run and Artifact Registry |
| CI/CD | `cloudbuild.yaml` — build, push, deploy |

## Deploying to Google Cloud

```bash
cd infra
terraform init
terraform apply -var project_id=YOUR_PROJECT
# then push to main, or trigger the Cloud Build pipeline, to ship a new revision
```

## Being upfront about the limits

I'd rather be honest about what this is than oversell it:

- Retrieval uses TF-IDF, not a neural embedding model, so the demo can run fully offline. `rag.py` has a single search seam, so swapping in a real embedding model and vector database wouldn't touch the rest of the app — but as it stands, please don't call TF-IDF an embedding model.
- The Cloud Run target is deliberate, not a shortcut. A single stateless service doesn't need Kubernetes, and I didn't want to force GKE, BigQuery, or Firestore into the core path just to check boxes — they're there as real, enable-able code instead.
- The mock LLM isn't a language model. It exists to prove the streaming and grounding behavior works offline. Real answers need an API key.
- The evaluation golden set is intentionally small — it demonstrates the method, not production-scale coverage. A real system would grow the set and add faithfulness and answer-quality checks on top.

## License

MIT
