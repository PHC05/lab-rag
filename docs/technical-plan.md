# Technical Plan (Offline VPN RAG)

## Stack

- Frontend: React + Ant Design
- Backend: FastAPI
- Vector DB: Qdrant
- Metadata DB: PostgreSQL
- Queue: Redis + Celery
- Models: local LLM API + local embedding + reranker

## Data Flow

1. User uploads document.
2. Async worker parses and chunks content.
3. Embedding vectors are indexed with `group_id` metadata.
4. Query path performs hybrid retrieval + rerank.
5. LLM generates concise answer from evidence and returns citations.

## Guardrails

- Force `group_id` filter in every retrieval call.
- Return refusal if confidence below threshold.
- Block long verbatim copy from source text.

## API Contracts (MVP)

- `POST /api/upload`
- `GET /api/upload/{task_id}`
- `POST /api/chat`
- `GET /api/docs`
- `POST /api/docs/{id}/reindex`
- `DELETE /api/docs/{id}`

