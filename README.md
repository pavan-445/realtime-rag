# Realtime RAG Assistant

A real-time retrieval-augmented generation (RAG) system. It answers questions by retrieving relevant context and streaming the response back token by token, with source citations.

This project covers the full stack end to end: a Python backend, a RAG pipeline with evaluation, real-time streaming, a React/TypeScript frontend, and a deployment setup on Google Cloud.

## Tech Stack

- Backend: Python, FastAPI
- Frontend: React, TypeScript, Vite
- Retrieval: TF-IDF (see Limitations below)
- Storage: SQLite (local), Cloud SQL / Firestore (optional, production)
- Infra: Docker, Terraform, Google Cloud Run
- CI/CD: Cloud Build

## Getting Started

No API keys are required to run this locally. The backend uses a mock model by default so you can see the full streaming flow offline.

Backend (run from the project root):
```bash
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload   # http://127.0.0.1:8000
```

Frontend (in a separate terminal):
```bash
cd frontend
npm install
npm run dev   # http://127.0.0.1:5173
```

To use a real model instead of the mock:
```bash
export ANTHROPIC_API_KEY=sk-...
# restart the backend
```

## Streaming

The `/chat` endpoint streams tokens using Server-Sent Events. Each token is sent as soon as it's generated, so the frontend renders the response incrementally instead of waiting for the full output.

Example event stream:
```
0.126s  event: sources
0.126s  data: ["deployment", "architecture", "rag_overview"]
0.126s  data: "Based "
0.146s  data: "on "
0.167s  data: "the "
0.187s  data: "retrieved "
```

## Evaluation

Retrieval quality is measured against a small golden set using the `/eval` endpoint. It reports hit rate and mean reciprocal rank (MRR).

```bash
curl -s http://127.0.0.1:8000/eval
# {"hit_rate_at_k": 1.0, "mrr": 1.0, ...}
```

## Project Structure

| Component | Location |
|---|---|
| API service | `backend/app.py` |
| RAG pipeline | `backend/rag.py` |
| Evaluation | `backend/eval.py` |
| LLM integration | `backend/llm.py` |
| Relational storage | `backend/store.py` (SQLite / Cloud SQL) |
| NoSQL storage (optional) | `backend/store_firestore.py` |
| Frontend | `frontend/` |
| Container config | `Dockerfile` |
| Infrastructure (Terraform) | `infra/main.tf` |
| CI/CD pipeline | `cloudbuild.yaml` |

## Deployment

Deploys to Google Cloud Run via Terraform:
```bash
cd infra
terraform init
terraform apply -var project_id=YOUR_PROJECT
```
Pushing to `main` or running the Cloud Build pipeline ships a new revision.

## Limitations

- Retrieval uses TF-IDF, not a neural embedding model. `rag.py` has a single search interface, so a real embedding model and vector database can be swapped in without changing the rest of the app.
- Deployment targets Cloud Run, not GKE. A single stateless service doesn't need Kubernetes.
- The default LLM is a mock. It demonstrates streaming and grounding behavior offline. Add an API key for real output.
- The evaluation set is small and meant to demonstrate the method, not provide production-scale coverage.

## License

MIT
