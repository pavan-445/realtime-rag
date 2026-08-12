# Realtime RAG Assistant

A small, real-time retrieval-augmented assistant. Ask a question, watch a
grounded answer stream back word by word, with the sources it used.

Built to demonstrate the core of a full-stack AI engineering role: a
Python API, a RAG pipeline with evaluation, live streaming, a React and
TypeScript frontend, and a reproducible Google Cloud deployment.

## What runs, right now, with no keys or cloud

The backend runs offline. A mock model streams a grounded answer so you
can see the real-time behavior end to end. Add an API key for real model
output. Nothing about the architecture changes.

```bash
# backend: run from the PROJECT ROOT, not from inside backend/
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload   # http://127.0.0.1:8000

# frontend (new terminal)
cd frontend
npm install
npm run dev                        # http://127.0.0.1:5173
```

For real model output instead of the mock:

```bash
export ANTHROPIC_API_KEY=sk-...    # then restart the backend
```

## Proof it streams in real time

The `/chat` endpoint sends each token as a separate Server-Sent Event.
Tokens arrive at increasing timestamps, so the browser paints words as
they are produced instead of waiting for the whole answer:

```
 0.126s  event: sources
 0.126s  data: ["deployment", "architecture", "rag_overview"]
 0.126s  data: "Based "
 0.146s  data: "on "
 0.167s  data: "the "
 0.187s  data: "retrieved "
```

## Retrieval evaluation

RAG fails silently when it retrieves the wrong document. `/eval` scores
retrieval against a small golden set with hit rate and mean reciprocal
rank:

```bash
curl -s http://127.0.0.1:8000/eval
# {"hit_rate_at_k": 1.0, "mrr": 1.0, ...}
```

## Where each job requirement lives

| Requirement | Where it is in this repo |
|---|---|
| Python, production style | `backend/` FastAPI service, typed, small modules |
| REST API and microservice | `backend/app.py` endpoints, containerized service |
| AI engineering: RAG, retrieval, eval | `backend/rag.py`, `backend/eval.py` |
| LLM integration and streaming | `backend/llm.py`, SSE in `backend/app.py` |
| Real-time | Server-Sent Events, token by token |
| React / TypeScript | `frontend/` Vite app, streaming chat UI |
| Relational database | `backend/store.py` (SQLite, becomes Cloud SQL) |
| NoSQL database | `backend/store_firestore.py` (optional Firestore) |
| GCP | `Dockerfile`, `cloudbuild.yaml`, `infra/main.tf` (Cloud Run) |
| IaC | `infra/main.tf` Terraform for Cloud Run and Artifact Registry |
| CI/CD | `cloudbuild.yaml` build, push, deploy |

## Deploy to Google Cloud

```bash
cd infra
terraform init
terraform apply -var project_id=YOUR_PROJECT
# then push to main, or run the Cloud Build pipeline, to ship a revision
```

## Honest limits, read before you present this

- The retriever uses TF-IDF so the demo runs offline. That is not a neural
  embedding. `rag.py` has a single `search` seam so a real embedding model
  and vector database drop in without touching the rest of the app. Say
  this if asked. Do not call TF-IDF an embedding model.
- GCP target is Cloud Run, not GKE. That is deliberate. A single stateless
  service does not need Kubernetes, and pretending it does is a red flag.
  GKE, BigQuery, and Firestore are represented as real, enable-able code,
  not forced into the core path.
- The mock LLM is not a language model. It proves streaming and grounding
  work offline. Real answers need an API key.
- The eval golden set is tiny. It shows the method. A real system grows it
  and adds faithfulness and answer-quality checks.

## License

MIT.
